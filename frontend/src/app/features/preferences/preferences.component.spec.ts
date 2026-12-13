import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { PreferencesRequest } from '../../core/models/api.models';
import { InteractionService } from '../../core/services/interaction.service';
import { PreferencesService } from '../../core/services/preferences.service';
import { ProductService } from '../../core/services/product.service';
import { SessionService } from '../../core/services/session.service';
import { PreferencesComponent } from './preferences.component';

describe('PreferencesComponent', () => {
  let resetSpy: ReturnType<typeof vi.fn>;
  let clearPrefsSpy: ReturnType<typeof vi.fn>;
  let clearInteractionsSpy: ReturnType<typeof vi.fn>;

  beforeEach(async () => {
    resetSpy = vi.fn().mockResolvedValue({
      session_id: 'new-session-id',
      created_at: '2026-01-01T00:00:00Z',
    });
    clearPrefsSpy = vi.fn();
    clearInteractionsSpy = vi.fn();

    const savedPrefs = signal<PreferencesRequest | null>({
      device_type: 'Laptop',
      budget: 6000,
      budget_flexibility: 0.1,
      workloads: { Programming: 'Intensive' },
      priorities: ['High performance'],
    });

    await TestBed.configureTestingModule({
      imports: [PreferencesComponent],
      providers: [
        provideRouter([]),
        provideHttpClient(),
        provideHttpClientTesting(),
        {
          provide: SessionService,
          useValue: {
            ensureSession: async () => ({ session_id: 's1', created_at: '2026-01-01T00:00:00Z' }),
            sessionId: signal('s1'),
            resetSession: resetSpy,
          },
        },
        {
          provide: PreferencesService,
          useValue: {
            preferences: savedPrefs.asReadonly(),
            loadPreferences: async () => savedPrefs(),
            clearLocalState: clearPrefsSpy,
          },
        },
        {
          provide: InteractionService,
          useValue: {
            loadInteractions: async () => [],
            clearLocalState: clearInteractionsSpy,
          },
        },
        {
          provide: ProductService,
          useValue: {
            getProduct: async () => null,
          },
        },
      ],
    }).compileComponents();
  });

  it('renders saved preferences and resets session on confirmation', async () => {
    const fixture = TestBed.createComponent(PreferencesComponent);
    fixture.detectChanges();
    await new Promise((resolve) => setTimeout(resolve, 0));
    fixture.detectChanges();

    const el = fixture.nativeElement as HTMLElement;
    expect(el.textContent).toContain('6,000 RON');
    expect(el.textContent).toContain('Programming');

    fixture.componentInstance.promptReset();
    fixture.detectChanges();
    await fixture.componentInstance.confirmResetProfile();
    fixture.detectChanges();

    expect(resetSpy).toHaveBeenCalledTimes(1);
    expect(clearPrefsSpy).toHaveBeenCalledTimes(1);
    expect(clearInteractionsSpy).toHaveBeenCalledTimes(1);
    expect(el.textContent).toContain('Your profile was reset');
  });
});
