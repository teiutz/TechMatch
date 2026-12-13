import { HttpErrorResponse, provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { Router, provideRouter } from '@angular/router';
import { InteractionService } from '../../core/services/interaction.service';
import { PreferencesService } from '../../core/services/preferences.service';
import { RecommendationService } from '../../core/services/recommendation.service';
import { SessionService } from '../../core/services/session.service';
import { ForYouComponent } from './for-you.component';

describe('ForYouComponent', () => {
  let getRecsSpy: ReturnType<typeof vi.fn>;
  let router: Router;

  beforeEach(async () => {
    getRecsSpy = vi.fn().mockResolvedValue({ items: [], total: 0 });

    await TestBed.configureTestingModule({
      imports: [ForYouComponent],
      providers: [
        provideRouter([]),
        provideHttpClient(),
        provideHttpClientTesting(),
        {
          provide: SessionService,
          useValue: {
            ensureSession: async () => ({ session_id: 's1', created_at: '2026-01-01T00:00:00Z' }),
            sessionId: signal('s1'),
          },
        },
        {
          provide: InteractionService,
          useValue: {
            loadInteractions: async () => [],
            likedCount: signal(0),
            dislikedCount: signal(0),
          },
        },
        {
          provide: PreferencesService,
          useValue: {
            loadPreferences: async () => ({ workloads: { Gaming: 'Moderate' } }),
          },
        },
        {
          provide: RecommendationService,
          useValue: {
            getRecommendations: getRecsSpy,
          },
        },
      ],
    }).compileComponents();

    router = TestBed.inject(Router);
    vi.spyOn(router, 'navigate').mockResolvedValue(true);
  });

  it('redirects to /questionnaire on 409 Conflict', async () => {
    getRecsSpy.mockRejectedValueOnce(
      new HttpErrorResponse({ status: 409, statusText: 'Conflict' })
    );

    const fixture = TestBed.createComponent(ForYouComponent);
    await fixture.componentInstance.ngOnInit();

    expect(router.navigate).toHaveBeenCalledWith(['/questionnaire']);
  });

  it('renders empty state with recovery actions when no recommendations are returned', async () => {
    const fixture = TestBed.createComponent(ForYouComponent);
    fixture.detectChanges();
    await new Promise((resolve) => setTimeout(resolve, 0));
    fixture.detectChanges();

    const el = fixture.nativeElement as HTMLElement;
    expect(el.textContent).toContain(
      'No recommendations available for your current preferences and feedback.'
    );
    expect(el.textContent).toContain('Edit Preferences');
    expect(el.textContent).toContain('Explore Products');
  });
});
