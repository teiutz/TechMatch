import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { Router, provideRouter } from '@angular/router';
import { PreferenceOptionsResponse } from '../../core/models/api.models';
import { PreferencesService } from '../../core/services/preferences.service';
import { SessionService } from '../../core/services/session.service';
import { QuestionnaireComponent } from './questionnaire.component';

const MOCK_OPTIONS: PreferenceOptionsResponse = {
  device_types: ['Laptop', 'Desktop'],
  workloads: ['Office and study', 'Gaming', 'Programming'],
  intensities: ['Basic', 'Moderate', 'Intensive'],
  priorities: [
    'High performance',
    'Affordable price',
    'Price-performance balance',
    'Portability',
    'Display size and resolution',
    'RAM and storage',
  ],
  budget_flexibilities: [0, 0.1, 0.2],
  operating_systems: ['Windows', 'macOS', 'Linux'],
  portability_options: ['Very important', 'Important', 'Moderately important'],
  display_sizes: ['Compact', 'Standard', 'Large'],
  resolutions: ['FHD', 'QHD', '4K'],
  brands: ['lenovo', 'asus'],
  cpu_brands: ['Intel', 'AMD'],
  gpu_brands: ['NVIDIA', 'AMD'],
  gpu_types: ['integrated', 'dedicated'],
  ram_options: [8, 16, 32, 64],
  storage_options: [256, 512, 1000, 2000],
  vram_options: [4, 6, 8, 12],
};

describe('QuestionnaireComponent', () => {
  let saveSpy: ReturnType<typeof vi.fn>;
  let router: Router;

  beforeEach(async () => {
    saveSpy = vi.fn().mockResolvedValue({ workloads: { Gaming: 'Moderate' } });

    await TestBed.configureTestingModule({
      imports: [QuestionnaireComponent],
      providers: [
        provideRouter([]),
        provideHttpClient(),
        provideHttpClientTesting(),
        {
          provide: SessionService,
          useValue: {
            ensureSession: async () => ({ session_id: 's1', created_at: '2026-01-01T00:00:00Z' }),
            sessionId: () => 's1',
          },
        },
        {
          provide: PreferencesService,
          useValue: {
            getOptions: async () => MOCK_OPTIONS,
            loadPreferences: async () => null,
            savePreferences: saveSpy,
          },
        },
      ],
    }).compileComponents();

    router = TestBed.inject(Router);
    vi.spyOn(router, 'navigate').mockResolvedValue(true);
  });

  it('skips Step 4 and hides laptop-only priorities when Desktop is selected', async () => {
    const fixture = TestBed.createComponent(QuestionnaireComponent);
    await fixture.componentInstance.ngOnInit();
    fixture.detectChanges();

    const comp = fixture.componentInstance;
    comp.setDeviceType('Desktop');
    fixture.detectChanges();

    expect(comp.visibleSteps().map((s) => s.number)).toEqual([1, 2, 3, 5, 6]);
    expect(comp.availablePriorities()).not.toContain('Portability');
    expect(comp.availablePriorities()).not.toContain('Display size and resolution');

    comp.nextStep(); // -> Step 2
    expect(comp.currentStep()).toBe(2);

    // Cannot advance Step 2 without a workload
    comp.nextStep();
    expect(comp.currentStep()).toBe(2);
    expect(comp.validationError()).toContain('at least one intended activity');

    comp.toggleWorkload('Gaming');
    comp.nextStep(); // -> Step 3
    expect(comp.currentStep()).toBe(3);

    comp.nextStep(); // -> Step 5 (skips 4 for Desktop)
    expect(comp.currentStep()).toBe(5);
  });

  it('submits preferences and navigates to /for-you', async () => {
    const fixture = TestBed.createComponent(QuestionnaireComponent);
    await fixture.componentInstance.ngOnInit();
    const comp = fixture.componentInstance;

    comp.setDeviceType('Laptop');
    comp.toggleWorkload('Programming');
    comp.setWorkloadIntensity('Programming', 'Intensive');
    await comp.submitQuestionnaire();

    expect(saveSpy).toHaveBeenCalledTimes(1);
    expect(saveSpy.mock.calls[0][0].workloads).toEqual({ Programming: 'Intensive' });
    expect(router.navigate).toHaveBeenCalledWith(['/for-you']);
  });
});
