import { HttpErrorResponse, provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { InteractionService } from '../../core/services/interaction.service';
import { PreferencesService } from '../../core/services/preferences.service';
import { RecommendationService } from '../../core/services/recommendation.service';
import { SessionService } from '../../core/services/session.service';
import { ForYouComponent } from './for-you.component';

describe('ForYouComponent', () => {
  let getRecsSpy: ReturnType<typeof vi.fn>;
  let loadPrefsSpy: ReturnType<typeof vi.fn>;

  beforeEach(async () => {
    getRecsSpy = vi.fn().mockResolvedValue({ items: [], total: 0 });
    loadPrefsSpy = vi.fn().mockResolvedValue({ workloads: { Gaming: 'Moderate' } });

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
            error: signal(null),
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
            loadPreferences: loadPrefsSpy,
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
  });

  it('shows questionnaire prompt on /for-you when preferences are not yet saved', async () => {
    loadPrefsSpy.mockResolvedValueOnce(null);

    const fixture = TestBed.createComponent(ForYouComponent);
    fixture.detectChanges();
    await new Promise((resolve) => setTimeout(resolve, 0));
    fixture.detectChanges();

    const el = fixture.nativeElement as HTMLElement;
    expect(fixture.componentInstance.needsQuestionnaire()).toBe(true);
    expect(el.textContent).toContain('Complete the questionnaire to see your recommendations');
    expect(el.textContent).toContain('Start Questionnaire');
    expect(getRecsSpy).not.toHaveBeenCalled();
  });

  it('shows questionnaire prompt on 409 Conflict', async () => {
    getRecsSpy.mockRejectedValueOnce(
      new HttpErrorResponse({ status: 409, statusText: 'Conflict' })
    );

    const fixture = TestBed.createComponent(ForYouComponent);
    fixture.detectChanges();
    await new Promise((resolve) => setTimeout(resolve, 0));
    fixture.detectChanges();

    const el = fixture.nativeElement as HTMLElement;
    expect(fixture.componentInstance.needsQuestionnaire()).toBe(true);
    expect(el.textContent).toContain('Complete the questionnaire to see your recommendations');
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
