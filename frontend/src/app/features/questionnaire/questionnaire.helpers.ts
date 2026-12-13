import {
  CPUBrand,
  DeviceType,
  DisplaySize,
  GPUBrand,
  GPUType,
  Intensity,
  OperatingSystem,
  Portability,
  PreferencesRequest,
  Priority,
  Resolution,
  Workload,
} from '../../core/models/api.models';

export type ConstraintMode = 'preferred' | 'required';

export interface QuestionnaireDraft {
  deviceType: DeviceType | null;
  hasBudget: boolean;
  budget: number | null;
  budgetFlexibility: 0 | 0.1 | 0.2;

  workloads: Partial<Record<Workload, Intensity>>;

  priorities: Priority[];

  osSelected: OperatingSystem[];
  osMode: ConstraintMode;

  portability: Portability | null;
  displaySize: DisplaySize | null;

  ram: number | null;
  ramMode: ConstraintMode;

  storage: number | null;
  storageMode: ConstraintMode;

  gpuType: GPUType | null;
  gpuTypeMode: ConstraintMode;

  vram: number | null;
  vramMode: ConstraintMode;

  resolution: Resolution | null;
  resolutionMode: ConstraintMode;

  brands: string[];
  brandsMode: ConstraintMode;

  cpuBrands: CPUBrand[];
  cpuBrandsMode: ConstraintMode;

  gpuBrands: GPUBrand[];
  gpuBrandsMode: ConstraintMode;
}

export const RESOLUTION_MEGAPIXELS: Record<Resolution, number> = {
  FHD: 2.0736,
  QHD: 3.6864,
  '4K': 8.2944,
};

export const PRICE_PERFORMANCE_PRIORITIES: readonly Priority[] = [
  'High performance',
  'Affordable price',
  'Price-performance balance',
];

export const LAPTOP_ONLY_PRIORITIES: readonly Priority[] = [
  'Portability',
  'Display size and resolution',
];

export const WORKLOAD_INFO: Record<
  Workload,
  { description: string; examples: Record<Intensity, string> }
> = {
  'Office and study': {
    description: 'Documents, presentations, online classes',
    examples: {
      Basic: 'Simple documents and slides',
      Moderate: 'Multitasking across office suites',
      Intensive: 'Complex spreadsheets and heavy multitasking',
    },
  },
  'Everyday use': {
    description: 'Web browsing, streaming, daily tasks',
    examples: {
      Basic: 'Web browsing and video streaming',
      Moderate: 'Multiple apps open simultaneously',
      Intensive: 'Heavy simultaneous daily workflows',
    },
  },
  Gaming: {
    description: 'PC video games',
    examples: {
      Basic: 'Casual and indie games',
      Moderate: 'Modern games at medium settings',
      Intensive: 'Demanding AAA titles at high settings',
    },
  },
  'Photo editing': {
    description: 'Photo retouching and image processing',
    examples: {
      Basic: 'Simple edits and cropping',
      Moderate: 'RAW files and batch adjustments',
      Intensive: 'Complex layered high-resolution projects',
    },
  },
  'Video editing and 3D': {
    description: 'Video production, 3D modeling, and rendering',
    examples: {
      Basic: 'Simple 1080p edits',
      Moderate: 'Medium video timelines and 3D scenes',
      Intensive: '4K rendering and complex 3D projects',
    },
  },
  Programming: {
    description: 'Software development and coding environments',
    examples: {
      Basic: 'Small scripts and learning projects',
      Moderate: 'Full IDEs and multi-service apps',
      Intensive: 'Containers, VMs, and large codebases',
    },
  },
  'AI and ML': {
    description: 'Machine learning, deep learning, and AI experiments',
    examples: {
      Basic: 'Learning and small notebooks',
      Moderate: 'Training moderate-sized models',
      Intensive: 'Demanding local model training and inference',
    },
  },
};

export const PORTABILITY_DESCRIPTIONS: Record<Portability, string> = {
  'Very important': 'Target weight around 1.3 kg',
  Important: 'Target weight around 1.7 kg',
  'Moderately important': 'Target weight around 2.2 kg',
};

export const DISPLAY_SIZE_DESCRIPTIONS: Record<DisplaySize, string> = {
  Compact: 'Under 15 inches',
  Standard: '15 to under 16 inches',
  Large: '16 inches or larger',
};

export function createEmptyDraft(): QuestionnaireDraft {
  return {
    deviceType: null,
    hasBudget: false,
    budget: null,
    budgetFlexibility: 0,
    workloads: {},
    priorities: [],
    osSelected: [],
    osMode: 'preferred',
    portability: null,
    displaySize: null,
    ram: null,
    ramMode: 'preferred',
    storage: null,
    storageMode: 'preferred',
    gpuType: null,
    gpuTypeMode: 'preferred',
    vram: null,
    vramMode: 'preferred',
    resolution: null,
    resolutionMode: 'preferred',
    brands: [],
    brandsMode: 'preferred',
    cpuBrands: [],
    cpuBrandsMode: 'preferred',
    gpuBrands: [],
    gpuBrandsMode: 'preferred',
  };
}

export function megapixelToResolution(mp: number | null | undefined): Resolution | null {
  if (!mp) {
    return null;
  }
  let closest: Resolution = 'FHD';
  let bestDiff = Infinity;
  for (const [res, val] of Object.entries(RESOLUTION_MEGAPIXELS) as Array<[Resolution, number]>) {
    const diff = Math.abs(val - mp);
    if (diff < bestDiff) {
      bestDiff = diff;
      closest = res;
    }
  }
  return closest;
}

export function hydrateDraftFromPreferences(prefs: PreferencesRequest): QuestionnaireDraft {
  const draft = createEmptyDraft();
  draft.deviceType = prefs.device_type ?? null;
  draft.hasBudget = prefs.budget !== null && prefs.budget !== undefined && prefs.budget > 0;
  draft.budget = draft.hasBudget ? (prefs.budget ?? null) : null;
  draft.budgetFlexibility = draft.hasBudget ? (prefs.budget_flexibility ?? 0) : 0;
  draft.workloads = { ...(prefs.workloads ?? {}) };
  draft.priorities = [...(prefs.priorities ?? [])];

  const catPref = prefs.categorical_preferences ?? {};
  const catReq = prefs.categorical_requirements ?? {};
  const numReq = prefs.numerical_requirements ?? {};

  if (catReq.os_type && catReq.os_type.length > 0) {
    draft.osSelected = [...catReq.os_type];
    draft.osMode = 'required';
  } else if (catPref.os_type && catPref.os_type.length > 0) {
    draft.osSelected = [...catPref.os_type];
    draft.osMode = 'preferred';
  }

  if (draft.deviceType !== 'Desktop') {
    draft.portability = prefs.portability ?? null;
    draft.displaySize = prefs.display_size ?? null;

    if (numReq.display_megapixels) {
      draft.resolution = megapixelToResolution(numReq.display_megapixels);
      draft.resolutionMode = 'required';
    } else if (prefs.preferred_resolution) {
      draft.resolution = prefs.preferred_resolution;
      draft.resolutionMode = 'preferred';
    }
  }

  if (numReq.ram_gb) {
    draft.ram = numReq.ram_gb;
    draft.ramMode = 'required';
  } else if (prefs.preferred_ram) {
    draft.ram = prefs.preferred_ram;
    draft.ramMode = 'preferred';
  }

  if (numReq.storage_gb) {
    draft.storage = numReq.storage_gb;
    draft.storageMode = 'required';
  } else if (prefs.preferred_storage) {
    draft.storage = prefs.preferred_storage;
    draft.storageMode = 'preferred';
  }

  if (catReq.gpu_type && catReq.gpu_type.length > 0) {
    draft.gpuType = catReq.gpu_type[0];
    draft.gpuTypeMode = 'required';
  } else if (catPref.gpu_type && catPref.gpu_type.length > 0) {
    draft.gpuType = catPref.gpu_type[0];
    draft.gpuTypeMode = 'preferred';
  }

  const isIntegratedRequired =
    draft.gpuType === 'integrated' && draft.gpuTypeMode === 'required';

  if (!isIntegratedRequired) {
    if (numReq.gpu_vram_gb) {
      draft.vram = numReq.gpu_vram_gb;
      draft.vramMode = 'required';
    } else if (prefs.preferred_vram) {
      draft.vram = prefs.preferred_vram;
      draft.vramMode = 'preferred';
    }
  }

  if (catReq.brand && catReq.brand.length > 0) {
    draft.brands = [...catReq.brand];
    draft.brandsMode = 'required';
  } else if (catPref.brand && catPref.brand.length > 0) {
    draft.brands = [...catPref.brand];
    draft.brandsMode = 'preferred';
  }

  if (catReq.cpu_brand && catReq.cpu_brand.length > 0) {
    draft.cpuBrands = [...catReq.cpu_brand];
    draft.cpuBrandsMode = 'required';
  } else if (catPref.cpu_brand && catPref.cpu_brand.length > 0) {
    draft.cpuBrands = [...catPref.cpu_brand];
    draft.cpuBrandsMode = 'preferred';
  }

  if (catReq.gpu_brand && catReq.gpu_brand.length > 0) {
    draft.gpuBrands = [...catReq.gpu_brand];
    draft.gpuBrandsMode = 'required';
  } else if (catPref.gpu_brand && catPref.gpu_brand.length > 0) {
    draft.gpuBrands = [...catPref.gpu_brand];
    draft.gpuBrandsMode = 'preferred';
  }

  return draft;
}

export function buildPreferencesPayload(draft: QuestionnaireDraft): PreferencesRequest {
  const isDesktop = draft.deviceType === 'Desktop';
  const hasValidBudget = draft.hasBudget && draft.budget !== null && draft.budget > 0;

  const filteredPriorities = isDesktop
    ? draft.priorities.filter((p) => !LAPTOP_ONLY_PRIORITIES.includes(p))
    : [...draft.priorities];

  const categoricalPreferences: NonNullable<PreferencesRequest['categorical_preferences']> = {};
  const categoricalRequirements: NonNullable<PreferencesRequest['categorical_requirements']> = {};
  const numericalRequirements: NonNullable<PreferencesRequest['numerical_requirements']> = {};

  if (draft.osSelected.length > 0) {
    if (draft.osMode === 'required') {
      categoricalRequirements.os_type = [...draft.osSelected];
    } else {
      categoricalPreferences.os_type = [...draft.osSelected];
    }
  }

  if (draft.brands.length > 0) {
    if (draft.brandsMode === 'required') {
      categoricalRequirements.brand = [...draft.brands];
    } else {
      categoricalPreferences.brand = [...draft.brands];
    }
  }

  if (draft.cpuBrands.length > 0) {
    if (draft.cpuBrandsMode === 'required') {
      categoricalRequirements.cpu_brand = [...draft.cpuBrands];
    } else {
      categoricalPreferences.cpu_brand = [...draft.cpuBrands];
    }
  }

  if (draft.gpuBrands.length > 0) {
    if (draft.gpuBrandsMode === 'required') {
      categoricalRequirements.gpu_brand = [...draft.gpuBrands];
    } else {
      categoricalPreferences.gpu_brand = [...draft.gpuBrands];
    }
  }

  if (draft.gpuType) {
    if (draft.gpuTypeMode === 'required') {
      categoricalRequirements.gpu_type = [draft.gpuType];
    } else {
      categoricalPreferences.gpu_type = [draft.gpuType];
    }
  }

  let preferredRam: number | null = null;
  if (draft.ram !== null) {
    if (draft.ramMode === 'required') {
      numericalRequirements.ram_gb = draft.ram;
    } else {
      preferredRam = draft.ram;
    }
  }

  let preferredStorage: number | null = null;
  if (draft.storage !== null) {
    if (draft.storageMode === 'required') {
      numericalRequirements.storage_gb = draft.storage;
    } else {
      preferredStorage = draft.storage;
    }
  }

  const isIntegratedRequired =
    draft.gpuType === 'integrated' && draft.gpuTypeMode === 'required';

  let preferredVram: number | null = null;
  if (!isIntegratedRequired && draft.vram !== null) {
    if (draft.vramMode === 'required') {
      numericalRequirements.gpu_vram_gb = draft.vram;
    } else {
      preferredVram = draft.vram;
    }
  }

  let preferredResolution: Resolution | null = null;
  if (!isDesktop && draft.resolution !== null) {
    if (draft.resolutionMode === 'required') {
      numericalRequirements.display_megapixels = RESOLUTION_MEGAPIXELS[draft.resolution];
    } else {
      preferredResolution = draft.resolution;
    }
  }

  const payload: PreferencesRequest = {
    device_type: draft.deviceType,
    budget: hasValidBudget ? draft.budget : null,
    budget_flexibility: hasValidBudget ? draft.budgetFlexibility : 0,
    workloads: { ...draft.workloads },
    priorities: filteredPriorities.slice(0, 2),
    categorical_preferences: categoricalPreferences,
    categorical_requirements: categoricalRequirements,
    numerical_requirements: numericalRequirements,
    portability: isDesktop ? null : draft.portability,
    display_size: isDesktop ? null : draft.displaySize,
    preferred_ram: preferredRam,
    preferred_storage: preferredStorage,
    preferred_vram: preferredVram,
    preferred_resolution: preferredResolution,
  };

  return payload;
}
