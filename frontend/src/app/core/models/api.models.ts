export type DeviceType = 'Laptop' | 'Desktop';

export type Workload =
  | 'Office and study'
  | 'Everyday use'
  | 'Gaming'
  | 'Photo editing'
  | 'Video editing and 3D'
  | 'Programming'
  | 'AI and ML';

export type Intensity = 'Basic' | 'Moderate' | 'Intensive';

export type Priority =
  | 'High performance'
  | 'Affordable price'
  | 'Price-performance balance'
  | 'Portability'
  | 'Display size and resolution'
  | 'RAM and storage';

export type OperatingSystem =
  | 'Windows'
  | 'macOS'
  | 'Linux'
  | 'ChromeOS'
  | 'Self-install';

export type CPUBrand = 'Intel' | 'AMD' | 'Apple' | 'Qualcomm';
export type GPUBrand = 'NVIDIA' | 'AMD' | 'Intel' | 'Apple' | 'Qualcomm';
export type GPUType = 'integrated' | 'dedicated';

export type Portability =
  | 'Very important'
  | 'Important'
  | 'Moderately important';

export type DisplaySize = 'Compact' | 'Standard' | 'Large';
export type Resolution = 'FHD' | 'QHD' | '4K';

export type InteractionType = 'like' | 'dislike';

export type RecommendationMethod =
  | 'knowledge_based'
  | 'content_based'
  | 'hybrid';

export type ProductSortBy =
  | 'price_asc'
  | 'price_desc'
  | 'cpu_desc'
  | 'gpu_desc'
  | 'ram_desc';

export interface SessionResponse {
  session_id: string;
  created_at: string;
}

export interface Product {
  product_id: number;
  product_name: string;
  brand: string;
  device_type: DeviceType;
  device_category: string | null;

  price_ron: number;
  price_currency: string;

  cpu_brand: string;
  cpu_family: string;
  cpu_series: string;
  cpu_model: string;
  cpu_core_count_resolved: number | null;
  cpu_benchmark_score: number;
  cpu_benchmark_match_type: string;

  gpu_brand: string;
  gpu_series: string;
  gpu_model: string;
  gpu_type: string;
  gpu_variant: string;
  gpu_vram_gb: number | null;
  has_dedicated_gpu: number;
  gpu_benchmark_score: number;
  gpu_benchmark_match_type: string;

  ram_gb: number;
  ram_type: string | null;
  storage_gb: number;

  operating_system: string;
  os_type: string;

  display_width_px: number | null;
  display_height_px: number | null;
  display_size_inch: number | null;
  display_megapixels: number | null;

  weight_kg: number | null;
  weight_type: string | null;

  retailer: string | null;
  product_url: string | null;
  availability: string | null;
  warranty_years: number | null;

  source_dataset: string;
}

export interface ProductListResponse {
  items: Product[];
  total: number;
  page: number;
  page_size: number;
}

export interface ProductFilterOptions {
  device_types: string[];
  brands: string[];
  cpu_brands: string[];
  gpu_brands: string[];
  gpu_types: string[];
  os_types: string[];
  ram_options: number[];
  storage_options: number[];
  min_price: number;
  max_price: number;
}

export interface ProductQueryParams {
  page?: number;
  page_size?: number;
  search?: string | null;
  device_type?: DeviceType | null;
  brands?: string[];
  cpu_brands?: string[];
  gpu_brands?: string[];
  min_price?: number | null;
  max_price?: number | null;
  min_ram?: number | null;
  min_storage?: number | null;
  gpu_type?: GPUType | null;
  os_types?: string[];
  sort_by?: ProductSortBy;
}

export interface PreferenceOptionsResponse {
  device_types: DeviceType[];
  workloads: Workload[];
  intensities: Intensity[];
  priorities: Priority[];
  budget_flexibilities: number[];
  operating_systems: OperatingSystem[];
  portability_options: Portability[];
  display_sizes: DisplaySize[];
  resolutions: Resolution[];
  brands: string[];
  cpu_brands: CPUBrand[];
  gpu_brands: GPUBrand[];
  gpu_types: GPUType[];
  ram_options: number[];
  storage_options: number[];
  vram_options: number[];
}

export interface CategoricalPreferences {
  brand?: string[];
  os_type?: OperatingSystem[];
  cpu_brand?: CPUBrand[];
  gpu_brand?: GPUBrand[];
  gpu_type?: GPUType[];
}

export interface NumericalRequirements {
  ram_gb?: number | null;
  storage_gb?: number | null;
  gpu_vram_gb?: number | null;
  display_megapixels?: number | null;
}

export interface PreferencesRequest {
  device_type?: DeviceType | null;
  budget?: number | null;
  budget_flexibility?: 0 | 0.1 | 0.2;
  workloads: Partial<Record<Workload, Intensity>>;
  priorities?: Priority[];
  categorical_preferences?: CategoricalPreferences;
  categorical_requirements?: CategoricalPreferences;
  numerical_requirements?: NumericalRequirements;
  portability?: Portability | null;
  display_size?: DisplaySize | null;
  preferred_ram?: number | null;
  preferred_storage?: number | null;
  preferred_vram?: number | null;
  preferred_resolution?: Resolution | null;
}

export interface InteractionResponse {
  product_id: number;
  interaction_type: InteractionType;
  updated_at: string;
}

export interface RecommendedProduct extends Product {
  kb_score: number | null;
  cb_score: number | null;
  hybrid_score: number | null;
  recommendation_method: RecommendationMethod;
  explanations: string[];
}

export interface RecommendationResponse {
  items: RecommendedProduct[];
  total: number;
}
