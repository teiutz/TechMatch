import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { RecommendedProduct } from '../models/api.models';
import { API_BASE_URL } from './api-config';
import { InteractionService } from './interaction.service';
import { RecommendationService } from './recommendation.service';
import { SessionService } from './session.service';

describe('RecommendationService', () => {
  let service: RecommendationService;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    service = TestBed.inject(RecommendationService);
  });

  it('preserves score 0 instead of falling back to null', () => {
    const product = {
      hybrid_score: 0,
      kb_score: 0.8,
      cb_score: 0.7,
    } as RecommendedProduct;

    expect(service.getDisplayScore(product)).toBe(0);
    expect(service.formatScoreLabel(0)).toBe('0%');
    expect(service.formatScoreLabel(null)).toBe('Not available');
  });
});

describe('InteractionService', () => {
  let service: InteractionService;
  let httpMock: HttpTestingController;
  let apiBase: string;

  beforeEach(() => {
    const sessionMock = {
      ensureSession: async () => ({ session_id: 'test-session', created_at: '2026-01-01T00:00:00Z' }),
      sessionId: () => 'test-session',
    };

    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
        { provide: SessionService, useValue: sessionMock },
      ],
    });
    service = TestBed.inject(InteractionService);
    httpMock = TestBed.inject(HttpTestingController);
    apiBase = TestBed.inject(API_BASE_URL);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('toggles like -> delete -> dislike cleanly', async () => {
    const likePromise = service.toggleInteraction(101, 'like');
    await Promise.resolve();

    const putReq = httpMock.expectOne(`${apiBase}/api/interactions/101`);
    expect(putReq.request.method).toBe('PUT');
    expect(putReq.request.body).toEqual({ interaction_type: 'like' });
    putReq.flush({ product_id: 101, interaction_type: 'like', updated_at: '2026-01-01T00:00:00Z' });

    expect(await likePromise).toBe('like');
    expect(service.getInteraction(101)).toBe('like');

    // Click like again -> DELETE
    const delPromise = service.toggleInteraction(101, 'like');
    await Promise.resolve();

    const delReq = httpMock.expectOne(`${apiBase}/api/interactions/101`);
    expect(delReq.request.method).toBe('DELETE');
    delReq.flush(null, { status: 204, statusText: 'No Content' });

    expect(await delPromise).toBeNull();
    expect(service.getInteraction(101)).toBeNull();
  });
});
