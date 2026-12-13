import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { API_BASE_URL } from '../services/api-config';
import { SessionStateService } from '../services/session-state.service';

const SESSION_REQUIRED_PATHS = [
  '/api/sessions/current',
  '/api/interactions',
  '/api/recommendations',
];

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

export const sessionInterceptor: HttpInterceptorFn = (req, next) => {
  const apiBaseUrl = inject(API_BASE_URL);
  const sessionState = inject(SessionStateService);

  if (!requiresSessionHeader(req.url, apiBaseUrl)) {
    return next(req);
  }

  const sessionId = sessionState.sessionId();
  if (!sessionId) {
    return next(req);
  }

  const cloned = req.clone({
    setHeaders: {
      'X-Session-ID': sessionId,
    },
  });

  return next(cloned);
};
