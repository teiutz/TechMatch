import {
  HttpBackend,
  HttpClient,
  HttpErrorResponse,
  HttpInterceptorFn,
  HttpRequest,
} from '@angular/common/http';
import { inject } from '@angular/core';
import { Observable, catchError, finalize, shareReplay, switchMap, throwError } from 'rxjs';
import { SessionResponse } from '../models/api.models';
import { API_BASE_URL } from '../services/api-config';
import { SessionStateService } from '../services/session-state.service';

const SESSION_REQUIRED_PATHS = [
  '/api/sessions/current',
  '/api/interactions',
  '/api/recommendations',
];

let pendingSessionCreation$: Observable<SessionResponse> | null = null;

function requiresSessionHeader(url: string, apiBaseUrl: string): boolean {
  const path = url.startsWith(apiBaseUrl) ? url.slice(apiBaseUrl.length) : url;
  if (!path.startsWith('/api/')) {
    return false;
  }
  if (path === '/api/preferences' || path.startsWith('/api/preferences?')) {
    return true;
  }
  return SESSION_REQUIRED_PATHS.some(
    (prefix) => path === prefix || path.startsWith(`${prefix}/`) || path.startsWith(`${prefix}?`)
  );
}

function isCurrentSessionCheck(url: string, apiBaseUrl: string): boolean {
  const path = url.startsWith(apiBaseUrl) ? url.slice(apiBaseUrl.length) : url;
  return path === '/api/sessions/current';
}

function attachSessionHeader(req: HttpRequest<unknown>, sessionId: string): HttpRequest<unknown> {
  return req.clone({
    setHeaders: {
      'X-Session-ID': sessionId,
    },
  });
}

export const sessionInterceptor: HttpInterceptorFn = (req, next) => {
  const apiBaseUrl = inject(API_BASE_URL);
  const sessionState = inject(SessionStateService);
  const httpBackend = inject(HttpBackend);

  if (!requiresSessionHeader(req.url, apiBaseUrl)) {
    return next(req);
  }

  const sessionId = sessionState.sessionId();
  const requestWithSession = sessionId ? attachSessionHeader(req, sessionId) : req;

  return next(requestWithSession).pipe(
    catchError((err: unknown) => {
      if (
        err instanceof HttpErrorResponse &&
        err.status === 404 &&
        err.error?.detail === 'Session not found.' &&
        !isCurrentSessionCheck(req.url, apiBaseUrl)
      ) {
        if (!pendingSessionCreation$) {
          sessionState.clearSessionId();
          const rawHttp = new HttpClient(httpBackend);
          pendingSessionCreation$ = rawHttp
            .post<SessionResponse>(`${apiBaseUrl}/api/sessions`, {})
            .pipe(
              finalize(() => {
                pendingSessionCreation$ = null;
              }),
              shareReplay(1)
            );
        }

        return pendingSessionCreation$.pipe(
          switchMap((created) => {
            sessionState.setSessionId(created.session_id);
            return next(attachSessionHeader(req, created.session_id));
          })
        );
      }

      return throwError(() => err);
    })
  );
};
