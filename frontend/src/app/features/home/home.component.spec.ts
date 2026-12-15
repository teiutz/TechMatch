import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { InteractionService } from '../../core/services/interaction.service';
import { PreferencesService } from '../../core/services/preferences.service';
import { SessionService } from '../../core/services/session.service';
import { HomeComponent } from './home.component';

describe('HomeComponent', () => {
  it('shows Start Questionnaire CTA for new users without preferences', async () => {
    await TestBed.configureTestingModule({
      imports: [HomeComponent],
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
          provide: PreferencesService,
          useValue: {
            loaded: signal(true),
            hasPreferences: signal(false),
            loadPreferences: async () => null,
          },
        },
        {
          provide: InteractionService,
          useValue: {
            likedCount: signal(0),
            loadInteractions: async () => [],
          },
        },
      ],
    }).compileComponents();

    const fixture = TestBed.createComponent(HomeComponent);
    fixture.detectChanges();
    await new Promise((resolve) => setTimeout(resolve, 0));
    fixture.detectChanges();

    const el = fixture.nativeElement as HTMLElement;
    expect(el.textContent).toContain('Start Questionnaire');
    expect(el.textContent).toContain('Explore 1,500+ Computers');
  });

  it('shows View My Recommendations CTA when preferences are saved', async () => {
    await TestBed.configureTestingModule({
      imports: [HomeComponent],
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
          provide: PreferencesService,
          useValue: {
            loaded: signal(true),
            hasPreferences: signal(true),
            loadPreferences: async () => ({ workloads: { Gaming: 'Moderate' } }),
          },
        },
        {
          provide: InteractionService,
          useValue: {
            likedCount: signal(2),
            loadInteractions: async () => [],
          },
        },
      ],
    }).compileComponents();

    const fixture = TestBed.createComponent(HomeComponent);
    fixture.detectChanges();
    await new Promise((resolve) => setTimeout(resolve, 0));
    fixture.detectChanges();

    const el = fixture.nativeElement as HTMLElement;
    expect(el.textContent).toContain('View My Recommendations');
    expect(el.textContent).toContain('2 liked computers refining your hybrid score');
  });
});
