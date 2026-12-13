import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { firstValueFrom } from 'rxjs';
import { API_BASE_URL } from '../services/api-config';
import { SessionStateService } from '../services/session-state.service';
import { sessionInterceptor } from './session.interceptor';

describe('sessionInterceptor', () => {
  let http: HttpClient;
  let httpMock: HttpTestingController;
  let sessionState: SessionStateService;
  let apiBase: string;

  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(withInterceptors([sessionInterceptor])),
        provideHttpClientTesting(),
      ],
    });
    http = TestBed.inject(HttpClient);
    httpMock = TestBed.inject(HttpTestingController);
    sessionState = TestBed.inject(SessionStateService);
    apiBase = TestBed.inject(API_BASE_URL);
  });

  afterEach(() => {
    httpMock.verify();
    localStorage.clear();
  });

  it('attaches X-Session-ID only on session-required routes', async () => {
    sessionState.setSessionId('abc-123');

    const publicPromise = firstValueFrom(http.get(`${apiBase}/api/preferences/options`));
    const publicReq = httpMock.expectOne(`${apiBase}/api/preferences/options`);
    expect(publicReq.request.headers.has('X-Session-ID')).toBe(false);
    publicReq.flush({});
    await publicPromise;

    const privatePromise = firstValueFrom(http.get(`${apiBase}/api/preferences`));
    const privateReq = httpMock.expectOne(`${apiBase}/api/preferences`);
    expect(privateReq.request.headers.get('X-Session-ID')).toBe('abc-123');
    privateReq.flush(null);
    await privatePromise;
  });

  it('recovers and retries when backend returns 404 Session not found.', async () => {
    sessionState.setSessionId('stale-session');

    const recsPromise = firstValueFrom(http.get(`${apiBase}/api/recommendations?top_n=10`));

    const firstReq = httpMock.expectOne(`${apiBase}/api/recommendations?top_n=10`);
    expect(firstReq.request.headers.get('X-Session-ID')).toBe('stale-session');
    firstReq.flush(
      { detail: 'Session not found.' },
      { status: 404, statusText: 'Not Found' }
    );

    const createReq = httpMock.expectOne(`${apiBase}/api/sessions`);
    expect(createReq.request.method).toBe('POST');
    createReq.flush({ session_id: 'fresh-session', created_at: '2026-01-01T00:00:00Z' });

    const retryReq = httpMock.expectOne(`${apiBase}/api/recommendations?top_n=10`);
    expect(retryReq.request.headers.get('X-Session-ID')).toBe('fresh-session');
    retryReq.flush({ items: [], total: 0 });

    const result = await recsPromise;
    expect(result).toEqual({ items: [], total: 0 });
    expect(sessionState.sessionId()).toBe('fresh-session');
  });

  it('does not recreate session on 404 Product not found.', async () => {
    sessionState.setSessionId('valid-session');

    const interactionPromise = firstValueFrom(
      http.put(`${apiBase}/api/interactions/99999`, { interaction_type: 'like' })
    ).catch((err) => err);

    const req = httpMock.expectOne(`${apiBase}/api/interactions/99999`);
    req.flush({ detail: 'Product not found.' }, { status: 404, statusText: 'Not Found' });

    const err = await interactionPromise;
    expect(err.status).toBe(404);
    expect(sessionState.sessionId()).toBe('valid-session');
  });
});
