import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import {
  CPUBrand,
  DeviceType,
  DisplaySize,
  GPUBrand,
  GPUType,
  Intensity,
  OperatingSystem,
  Portability,
  PreferenceOptionsResponse,
  Priority,
  Resolution,
  Workload,
} from '../../core/models/api.models';
import {
  extractApiErrorMessage,
  formatBrandLabel,
  formatPriceRon,
  formatStorage,
} from '../../core/services/error-utils';
import { PreferencesService } from '../../core/services/preferences.service';
import { SessionService } from '../../core/services/session.service';
import { ErrorBannerComponent } from '../../shared/components/error-banner/error-banner.component';
import {
  ConstraintMode,
  DISPLAY_SIZE_DESCRIPTIONS,
  LAPTOP_ONLY_PRIORITIES,
  PORTABILITY_DESCRIPTIONS,
  PRICE_PERFORMANCE_PRIORITIES,
  QuestionnaireDraft,
  WORKLOAD_INFO,
  buildPreferencesPayload,
  createEmptyDraft,
  hydrateDraftFromPreferences,
} from './questionnaire.helpers';

interface StepMeta {
  number: number;
  title: string;
}

@Component({
  selector: 'app-questionnaire',
  standalone: true,
  imports: [FormsModule, ErrorBannerComponent],
  templateUrl: './questionnaire.component.html',
  styleUrl: './questionnaire.component.css',
})
export class QuestionnaireComponent implements OnInit {
  private readonly preferencesService = inject(PreferencesService);
  private readonly sessionService = inject(SessionService);
  private readonly router = inject(Router);
  private readonly route = inject(ActivatedRoute);

  readonly loading = signal(true);
  readonly submitting = signal(false);
  readonly loadError = signal<string | null>(null);
  readonly submitError = signal<string | null>(null);
  readonly validationError = signal<string | null>(null);

  readonly options = signal<PreferenceOptionsResponse | null>(null);
  readonly draft = signal<QuestionnaireDraft>(createEmptyDraft());
  readonly currentStep = signal(1);

  readonly workloadInfo = WORKLOAD_INFO;
  readonly portabilityDescriptions = PORTABILITY_DESCRIPTIONS;
  readonly displaySizeDescriptions = DISPLAY_SIZE_DESCRIPTIONS;
  protected readonly Math = Math;

  readonly isDesktop = computed(() => this.draft().deviceType === 'Desktop');
  readonly isIntegratedRequired = computed(
    () =>
      this.draft().gpuType === 'integrated' && this.draft().gpuTypeMode === 'required'
  );

  readonly visibleSteps = computed<StepMeta[]>(() => {
    const steps: StepMeta[] = [
      { number: 1, title: 'Device & Budget' },
      { number: 2, title: 'Intended Usage' },
      { number: 3, title: 'Priorities & OS' },
    ];
    if (!this.isDesktop()) {
      steps.push({ number: 4, title: 'Portability & Display' });
    }
    steps.push(
      { number: 5, title: 'Hardware Specs' },
      { number: 6, title: 'Review' }
    );
    return steps;
  });

  readonly selectedWorkloadsList = computed(() =>
    Object.entries(this.draft().workloads) as Array<[Workload, Intensity]>
  );

  readonly maxAllowedBudgetPreview = computed(() => {
    const current = this.draft();
    if (!current.hasBudget || !current.budget || current.budget <= 0) {
      return null;
    }
    return formatPriceRon(current.budget * (1 + current.budgetFlexibility));
  });

  readonly availablePriorities = computed(() => {
    const all = this.options()?.priorities ?? [];
    if (!this.isDesktop()) {
      return all;
    }
    return all.filter((p) => !LAPTOP_ONLY_PRIORITIES.includes(p));
  });

  readonly reviewSummaryPayload = computed(() => buildPreferencesPayload(this.draft()));

  async ngOnInit(): Promise<void> {
    const stepParam = Number(this.route.snapshot.queryParamMap.get('step'));
    await this.loadData(Number.isInteger(stepParam) && stepParam >= 1 && stepParam <= 6 ? stepParam : 1);
  }

  async loadData(initialStep = 1): Promise<void> {
    this.loading.set(true);
    this.loadError.set(null);

    try {
      await this.sessionService.ensureSession();
      const [opts, existingPrefs] = await Promise.all([
        this.preferencesService.getOptions(),
        this.preferencesService.loadPreferences().catch(() => null),
      ]);
      this.options.set(opts);

      if (existingPrefs) {
        this.draft.set(hydrateDraftFromPreferences(existingPrefs));
      }

      if (initialStep === 4 && this.draft().deviceType === 'Desktop') {
        this.currentStep.set(5);
      } else {
        this.currentStep.set(initialStep);
      }
    } catch (err) {
      this.loadError.set(
        extractApiErrorMessage(err, 'Failed to load questionnaire options.')
      );
    } finally {
      this.loading.set(false);
    }
  }

  formatBrand(value: string): string {
    return formatBrandLabel(value);
  }

  formatStorageLabel(gb: number): string {
    return formatStorage(gb);
  }

  formatPrice(amount: number): string {
    return formatPriceRon(amount);
  }

  formatFlexLabel(flex: number): string {
    if (flex === 0) {
      return 'Strict budget — 0%';
    }
    return `Up to ${Math.round(flex * 100)}% above my budget`;
  }

  // Step 1 handlers
  setDeviceType(deviceType: DeviceType | null): void {
    this.validationError.set(null);
    this.draft.update((d) => {
      if (deviceType === 'Desktop') {
        return {
          ...d,
          deviceType,
          portability: null,
          displaySize: null,
          resolution: null,
          priorities: d.priorities.filter((p) => !LAPTOP_ONLY_PRIORITIES.includes(p)),
        };
      }
      return { ...d, deviceType };
    });
  }

  setHasBudget(hasBudget: boolean): void {
    this.validationError.set(null);
    this.draft.update((d) => ({
      ...d,
      hasBudget,
      budget: hasBudget ? d.budget : null,
      budgetFlexibility: hasBudget ? d.budgetFlexibility : 0,
    }));
  }

  setBudgetValue(raw: string | number | null): void {
    this.validationError.set(null);
    const num = raw === '' || raw === null ? null : Number(raw);
    this.draft.update((d) => ({
      ...d,
      hasBudget: true,
      budget: num !== null && Number.isFinite(num) ? num : null,
    }));
  }

  setBudgetFlexibility(flex: number): void {
    const normalized = (flex === 0.1 || flex === 0.2 ? flex : 0) as 0 | 0.1 | 0.2;
    this.draft.update((d) => ({ ...d, budgetFlexibility: normalized }));
  }

  // Step 2 handlers
  isWorkloadSelected(workload: Workload): boolean {
    return workload in this.draft().workloads;
  }

  getWorkloadIntensity(workload: Workload): Intensity {
    return this.draft().workloads[workload] ?? 'Moderate';
  }

  toggleWorkload(workload: Workload): void {
    this.validationError.set(null);
    this.draft.update((d) => {
      const nextWorkloads = { ...d.workloads };
      if (workload in nextWorkloads) {
        delete nextWorkloads[workload];
      } else {
        nextWorkloads[workload] = 'Moderate';
      }
      return { ...d, workloads: nextWorkloads };
    });
  }

  setWorkloadIntensity(workload: Workload, intensity: Intensity): void {
    this.draft.update((d) => ({
      ...d,
      workloads: {
        ...d.workloads,
        [workload]: intensity,
      },
    }));
  }

  // Step 3 handlers
  isPrioritySelected(priority: Priority): boolean {
    return this.draft().priorities.includes(priority);
  }

  togglePriority(priority: Priority): void {
    this.validationError.set(null);
    this.draft.update((d) => {
      if (d.priorities.includes(priority)) {
        return {
          ...d,
          priorities: d.priorities.filter((p) => p !== priority),
        };
      }

      let next = [...d.priorities];
      if (PRICE_PERFORMANCE_PRIORITIES.includes(priority)) {
        next = next.filter((p) => !PRICE_PERFORMANCE_PRIORITIES.includes(p));
      }

      if (next.length >= 2) {
        next = [next[1], priority];
      } else {
        next.push(priority);
      }

      return { ...d, priorities: next };
    });
  }

  clearPriorities(): void {
    this.draft.update((d) => ({ ...d, priorities: [] }));
  }

  isOsSelected(os: OperatingSystem): boolean {
    return this.draft().osSelected.includes(os);
  }

  toggleOs(os: OperatingSystem): void {
    this.draft.update((d) => {
      const exists = d.osSelected.includes(os);
      const osSelected = exists
        ? d.osSelected.filter((item) => item !== os)
        : [...d.osSelected, os];
      return { ...d, osSelected };
    });
  }

  clearOs(): void {
    this.draft.update((d) => ({ ...d, osSelected: [] }));
  }

  setOsMode(mode: ConstraintMode): void {
    this.draft.update((d) => ({ ...d, osMode: mode }));
  }

  // Step 4 handlers
  setPortability(portability: Portability | null): void {
    this.draft.update((d) => ({ ...d, portability }));
  }

  setDisplaySize(displaySize: DisplaySize | null): void {
    this.draft.update((d) => ({ ...d, displaySize }));
  }

  // Step 5 handlers
  setRam(ram: number | null): void {
    this.draft.update((d) => ({ ...d, ram }));
  }

  setRamMode(ramMode: ConstraintMode): void {
    this.draft.update((d) => ({ ...d, ramMode }));
  }

  setStorage(storage: number | null): void {
    this.draft.update((d) => ({ ...d, storage }));
  }

  setStorageMode(storageMode: ConstraintMode): void {
    this.draft.update((d) => ({ ...d, storageMode }));
  }

  setGpuType(gpuType: GPUType | null): void {
    this.draft.update((d) => {
      const integratedReq = gpuType === 'integrated' && d.gpuTypeMode === 'required';
      return {
        ...d,
        gpuType,
        vram: integratedReq ? null : d.vram,
      };
    });
  }

  setGpuTypeMode(gpuTypeMode: ConstraintMode): void {
    this.draft.update((d) => {
      const integratedReq = d.gpuType === 'integrated' && gpuTypeMode === 'required';
      return {
        ...d,
        gpuTypeMode,
        vram: integratedReq ? null : d.vram,
      };
    });
  }

  setVram(vram: number | null): void {
    this.draft.update((d) => ({ ...d, vram }));
  }

  setVramMode(vramMode: ConstraintMode): void {
    this.draft.update((d) => ({ ...d, vramMode }));
  }

  setResolution(resolution: Resolution | null): void {
    this.draft.update((d) => ({ ...d, resolution }));
  }

  setResolutionMode(resolutionMode: ConstraintMode): void {
    this.draft.update((d) => ({ ...d, resolutionMode }));
  }

  toggleBrand(brand: string): void {
    this.draft.update((d) => ({
      ...d,
      brands: d.brands.includes(brand)
        ? d.brands.filter((b) => b !== brand)
        : [...d.brands, brand],
    }));
  }

  clearBrands(): void {
    this.draft.update((d) => ({ ...d, brands: [] }));
  }

  setBrandsMode(brandsMode: ConstraintMode): void {
    this.draft.update((d) => ({ ...d, brandsMode }));
  }

  toggleCpuBrand(brand: CPUBrand): void {
    this.draft.update((d) => ({
      ...d,
      cpuBrands: d.cpuBrands.includes(brand)
        ? d.cpuBrands.filter((b) => b !== brand)
        : [...d.cpuBrands, brand],
    }));
  }

  clearCpuBrands(): void {
    this.draft.update((d) => ({ ...d, cpuBrands: [] }));
  }

  setCpuBrandsMode(cpuBrandsMode: ConstraintMode): void {
    this.draft.update((d) => ({ ...d, cpuBrandsMode }));
  }

  toggleGpuBrand(brand: GPUBrand): void {
    this.draft.update((d) => ({
      ...d,
      gpuBrands: d.gpuBrands.includes(brand)
        ? d.gpuBrands.filter((b) => b !== brand)
        : [...d.gpuBrands, brand],
    }));
  }

  clearGpuBrands(): void {
    this.draft.update((d) => ({ ...d, gpuBrands: [] }));
  }

  setGpuBrandsMode(gpuBrandsMode: ConstraintMode): void {
    this.draft.update((d) => ({ ...d, gpuBrandsMode }));
  }

  // Navigation
  validateCurrentStep(): boolean {
    const step = this.currentStep();
    const d = this.draft();

    if (step === 1 && d.hasBudget) {
      if (d.budget === null || !Number.isFinite(d.budget) || d.budget <= 0) {
        this.validationError.set(
          'Please enter a positive budget in RON or choose "I don\'t have a fixed budget".'
        );
        return false;
      }
    }

    if (step === 2 && Object.keys(d.workloads).length === 0) {
      this.validationError.set('Please select at least one intended activity to continue.');
      return false;
    }

    this.validationError.set(null);
    return true;
  }

  goToStep(stepNumber: number): void {
    if (stepNumber === 4 && this.isDesktop()) {
      return;
    }
    if (stepNumber > this.currentStep() && !this.validateCurrentStep()) {
      return;
    }
    this.validationError.set(null);
    this.currentStep.set(stepNumber);
  }

  nextStep(): void {
    if (!this.validateCurrentStep()) {
      return;
    }
    const step = this.currentStep();
    if (step === 3 && this.isDesktop()) {
      this.currentStep.set(5);
      return;
    }
    if (step < 6) {
      this.currentStep.set(step + 1);
    }
  }

  prevStep(): void {
    this.validationError.set(null);
    const step = this.currentStep();
    if (step === 5 && this.isDesktop()) {
      this.currentStep.set(3);
      return;
    }
    if (step > 1) {
      this.currentStep.set(step - 1);
    }
  }

  skipToReview(): void {
    this.validationError.set(null);
    this.currentStep.set(6);
  }

  async submitQuestionnaire(): Promise<void> {
    const d = this.draft();
    if (Object.keys(d.workloads).length === 0) {
      this.currentStep.set(2);
      this.validationError.set('Please select at least one intended activity.');
      return;
    }
    if (d.hasBudget && (d.budget === null || d.budget <= 0)) {
      this.currentStep.set(1);
      this.validationError.set('Please enter a valid positive budget or select no fixed budget.');
      return;
    }

    this.submitting.set(true);
    this.submitError.set(null);

    try {
      const payload = buildPreferencesPayload(d);
      await this.preferencesService.savePreferences(payload);
      await this.router.navigate(['/for-you']);
    } catch (err) {
      this.submitError.set(
        extractApiErrorMessage(err, 'Could not save your preferences. Please review your answers.')
      );
    } finally {
      this.submitting.set(false);
    }
  }
}
