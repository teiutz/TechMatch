import { PreferencesRequest } from '../../core/models/api.models';
import {
  RESOLUTION_MEGAPIXELS,
  buildPreferencesPayload,
  createEmptyDraft,
  hydrateDraftFromPreferences,
} from './questionnaire.helpers';

describe('questionnaire helpers', () => {
  it('strips laptop-only fields and priorities when deviceType is Desktop', () => {
    const draft = createEmptyDraft();
    draft.deviceType = 'Desktop';
    draft.workloads = { Gaming: 'Intensive' };
    draft.priorities = ['High performance', 'Portability'];
    draft.portability = 'Very important';
    draft.displaySize = 'Compact';
    draft.resolution = '4K';
    draft.resolutionMode = 'required';

    const payload = buildPreferencesPayload(draft);

    expect(payload.device_type).toBe('Desktop');
    expect(payload.portability).toBeNull();
    expect(payload.display_size).toBeNull();
    expect(payload.preferred_resolution).toBeNull();
    expect(payload.numerical_requirements?.display_megapixels).toBeUndefined();
    expect(payload.priorities).toEqual(['High performance']);
  });

  it('strips VRAM fields when integrated graphics is required', () => {
    const draft = createEmptyDraft();
    draft.deviceType = 'Laptop';
    draft.workloads = { 'Everyday use': 'Basic' };
    draft.gpuType = 'integrated';
    draft.gpuTypeMode = 'required';
    draft.vram = 8;
    draft.vramMode = 'required';

    const payload = buildPreferencesPayload(draft);

    expect(payload.categorical_requirements?.gpu_type).toEqual(['integrated']);
    expect(payload.preferred_vram).toBeNull();
    expect(payload.numerical_requirements?.gpu_vram_gb).toBeUndefined();
  });

  it('resets budget_flexibility to 0 when budget is not set', () => {
    const draft = createEmptyDraft();
    draft.hasBudget = false;
    draft.budget = 5000;
    draft.budgetFlexibility = 0.2;
    draft.workloads = { Programming: 'Moderate' };

    const payload = buildPreferencesPayload(draft);

    expect(payload.budget).toBeNull();
    expect(payload.budget_flexibility).toBe(0);
  });

  it('separates preferred and required hardware constraints accurately', () => {
    const draft = createEmptyDraft();
    draft.deviceType = 'Laptop';
    draft.hasBudget = true;
    draft.budget = 6000;
    draft.budgetFlexibility = 0.1;
    draft.workloads = { Programming: 'Intensive', 'AI and ML': 'Moderate' };
    draft.osSelected = ['Windows', 'Linux'];
    draft.osMode = 'required';
    draft.ram = 32;
    draft.ramMode = 'preferred';
    draft.storage = 1000;
    draft.storageMode = 'required';
    draft.resolution = 'QHD';
    draft.resolutionMode = 'required';
    draft.brands = ['lenovo', 'asus'];
    draft.brandsMode = 'preferred';

    const payload = buildPreferencesPayload(draft);

    expect(payload.categorical_requirements?.os_type).toEqual(['Windows', 'Linux']);
    expect(payload.preferred_ram).toBe(32);
    expect(payload.numerical_requirements?.ram_gb).toBeUndefined();
    expect(payload.preferred_storage).toBeNull();
    expect(payload.numerical_requirements?.storage_gb).toBe(1000);
    expect(payload.numerical_requirements?.display_megapixels).toBe(RESOLUTION_MEGAPIXELS.QHD);
    expect(payload.categorical_preferences?.brand).toEqual(['lenovo', 'asus']);
  });

  it('hydrates draft cleanly from saved PreferencesRequest', () => {
    const saved: PreferencesRequest = {
      device_type: 'Laptop',
      budget: 7500,
      budget_flexibility: 0.2,
      workloads: { Gaming: 'Moderate', Programming: 'Intensive' },
      priorities: ['High performance', 'RAM and storage'],
      categorical_requirements: { os_type: ['Windows'], gpu_type: ['dedicated'] },
      categorical_preferences: { brand: ['lenovo'] },
      numerical_requirements: { ram_gb: 32, gpu_vram_gb: 8, display_megapixels: 3.6864 },
      portability: 'Important',
      display_size: 'Standard',
      preferred_storage: 1000,
    };

    const draft = hydrateDraftFromPreferences(saved);

    expect(draft.deviceType).toBe('Laptop');
    expect(draft.hasBudget).toBe(true);
    expect(draft.budget).toBe(7500);
    expect(draft.budgetFlexibility).toBe(0.2);
    expect(draft.osSelected).toEqual(['Windows']);
    expect(draft.osMode).toBe('required');
    expect(draft.ram).toBe(32);
    expect(draft.ramMode).toBe('required');
    expect(draft.storage).toBe(1000);
    expect(draft.storageMode).toBe('preferred');
    expect(draft.resolution).toBe('QHD');
    expect(draft.resolutionMode).toBe('required');
    expect(draft.brands).toEqual(['lenovo']);
    expect(draft.brandsMode).toBe('preferred');
  });
});
