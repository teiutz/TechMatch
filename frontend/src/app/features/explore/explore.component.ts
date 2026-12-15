import { Component, ElementRef, OnDestroy, OnInit, ViewChild, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, ParamMap, Router, RouterLink } from '@angular/router';
import {
  DeviceType,
  GPUType,
  Product,
  ProductFilterOptions,
  ProductQueryParams,
  ProductSortBy,
} from '../../core/models/api.models';
import {
  extractApiErrorMessage,
  formatBrandLabel,
  formatPriceRon,
  formatStorage,
} from '../../core/services/error-utils';
import { InteractionService } from '../../core/services/interaction.service';
import { ProductService } from '../../core/services/product.service';
import { SessionService } from '../../core/services/session.service';
import { ErrorBannerComponent } from '../../shared/components/error-banner/error-banner.component';
import { ProductCardComponent } from '../../shared/components/product-card/product-card.component';
import { SkeletonCardComponent } from '../../shared/components/skeleton-card/skeleton-card.component';

interface ExploreFilterState {
  page: number;
  pageSize: number;
  search: string;
  deviceType: DeviceType | '';
  brands: string[];
  cpuBrands: string[];
  gpuBrands: string[];
  osTypes: string[];
  gpuType: GPUType | '';
  minPrice: number | null;
  maxPrice: number | null;
  minRam: number | null;
  minStorage: number | null;
  sortBy: ProductSortBy;
}

function createDefaultFilters(): ExploreFilterState {
  return {
    page: 1,
    pageSize: 20,
    search: '',
    deviceType: '',
    brands: [],
    cpuBrands: [],
    gpuBrands: [],
    osTypes: [],
    gpuType: '',
    minPrice: null,
    maxPrice: null,
    minRam: null,
    minStorage: null,
    sortBy: 'price_asc',
  };
}

@Component({
  selector: 'app-explore',
  standalone: true,
  imports: [
    FormsModule,
    RouterLink,
    ProductCardComponent,
    SkeletonCardComponent,
    ErrorBannerComponent,
  ],
  templateUrl: './explore.component.html',
  styleUrl: './explore.component.css',
})
export class ExploreComponent implements OnInit, OnDestroy {
  private readonly productService = inject(ProductService);
  private readonly interactionService = inject(InteractionService);
  private readonly sessionService = inject(SessionService);
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);

  private searchDebounceTimer: ReturnType<typeof setTimeout> | null = null;
  @ViewChild('resultsArea') private resultsAreaRef?: ElementRef<HTMLElement>;

  readonly filterOptions = signal<ProductFilterOptions | null>(null);
  readonly filters = signal<ExploreFilterState>(createDefaultFilters());

  readonly products = signal<Product[]>([]);
  readonly total = signal(0);
  readonly loading = signal(true);
  readonly error = signal<string | null>(null);
  readonly priceError = signal<string | null>(null);
  readonly actionError = signal<string | null>(null);
  readonly compareNotice = signal<string | null>(null);
  readonly mobileFiltersOpen = signal(false);

  readonly skeletons = [1, 2, 3, 4, 5, 6];

  readonly totalPages = computed(() => {
    const size = this.filters().pageSize;
    return Math.max(1, Math.ceil(this.total() / size));
  });

  readonly activeFilterCount = computed(() => {
    const f = this.filters();
    let count = 0;
    if (f.search.trim()) count++;
    if (f.deviceType) count++;
    if (f.brands.length > 0) count++;
    if (f.cpuBrands.length > 0) count++;
    if (f.gpuBrands.length > 0) count++;
    if (f.osTypes.length > 0) count++;
    if (f.gpuType) count++;
    if (f.minPrice !== null) count++;
    if (f.maxPrice !== null) count++;
    if (f.minRam !== null) count++;
    if (f.minStorage !== null) count++;
    return count;
  });

  async ngOnInit(): Promise<void> {
    this.filters.set(this.readFiltersFromQuery(this.route.snapshot.queryParamMap));

    await Promise.allSettled([
      this.sessionService.ensureSession().then(() => this.interactionService.loadInteractions()),
      this.loadFilterOptions(),
    ]);

    await this.fetchProducts();
  }

  ngOnDestroy(): void {
    if (this.searchDebounceTimer) {
      clearTimeout(this.searchDebounceTimer);
    }
  }

  private async loadFilterOptions(): Promise<void> {
    try {
      const options = await this.productService.getFilterOptions();
      this.filterOptions.set(options);
    } catch {
      // Handled gracefully if catalog fetch also errors
    }
  }

  private readFiltersFromQuery(params: ParamMap): ExploreFilterState {
    const state = createDefaultFilters();
    const page = Number(params.get('page'));
    if (Number.isInteger(page) && page >= 1) state.page = page;

    const search = params.get('search');
    if (search) state.search = search;

    const deviceType = params.get('device_type');
    if (deviceType === 'Laptop' || deviceType === 'Desktop') {
      state.deviceType = deviceType;
    }

    state.brands = params.getAll('brands');
    state.cpuBrands = params.getAll('cpu_brands');
    state.gpuBrands = params.getAll('gpu_brands');
    state.osTypes = params.getAll('os_types');

    const gpuType = params.get('gpu_type');
    if (gpuType === 'integrated' || gpuType === 'dedicated') {
      state.gpuType = gpuType;
    }

    const minPrice = params.get('min_price');
    if (minPrice !== null && minPrice !== '' && Number.isFinite(Number(minPrice))) {
      state.minPrice = Number(minPrice);
    }

    const maxPrice = params.get('max_price');
    if (maxPrice !== null && maxPrice !== '' && Number.isFinite(Number(maxPrice))) {
      state.maxPrice = Number(maxPrice);
    }

    const minRam = params.get('min_ram');
    if (minRam !== null && minRam !== '' && Number.isFinite(Number(minRam))) {
      state.minRam = Number(minRam);
    }

    const minStorage = params.get('min_storage');
    if (minStorage !== null && minStorage !== '' && Number.isFinite(Number(minStorage))) {
      state.minStorage = Number(minStorage);
    }

    const sortBy = params.get('sort_by') as ProductSortBy | null;
    if (
      sortBy === 'price_asc' ||
      sortBy === 'price_desc' ||
      sortBy === 'cpu_desc' ||
      sortBy === 'gpu_desc' ||
      sortBy === 'ram_desc'
    ) {
      state.sortBy = sortBy;
    }

    return state;
  }

  private syncQueryParams(): void {
    const f = this.filters();
    const queryParams: Record<string, string | string[] | null> = {
      page: f.page > 1 ? String(f.page) : null,
      search: f.search.trim() ? f.search.trim() : null,
      device_type: f.deviceType || null,
      brands: f.brands.length > 0 ? f.brands : null,
      cpu_brands: f.cpuBrands.length > 0 ? f.cpuBrands : null,
      gpu_brands: f.gpuBrands.length > 0 ? f.gpuBrands : null,
      os_types: f.osTypes.length > 0 ? f.osTypes : null,
      gpu_type: f.gpuType || null,
      min_price: f.minPrice !== null ? String(f.minPrice) : null,
      max_price: f.maxPrice !== null ? String(f.maxPrice) : null,
      min_ram: f.minRam !== null ? String(f.minRam) : null,
      min_storage: f.minStorage !== null ? String(f.minStorage) : null,
      sort_by: f.sortBy !== 'price_asc' ? f.sortBy : null,
    };

    void this.router.navigate([], {
      relativeTo: this.route,
      queryParams,
      replaceUrl: true,
    });
  }

  async fetchProducts(): Promise<void> {
    const f = this.filters();
    if (f.minPrice !== null && f.maxPrice !== null && f.minPrice > f.maxPrice) {
      this.priceError.set('Minimum price cannot exceed maximum price.');
      return;
    }
    this.priceError.set(null);

    this.loading.set(true);
    this.error.set(null);
    this.syncQueryParams();

    const query: ProductQueryParams = {
      page: f.page,
      page_size: f.pageSize,
      search: f.search.trim() || null,
      device_type: f.deviceType || null,
      brands: f.brands,
      cpu_brands: f.cpuBrands,
      gpu_brands: f.gpuBrands,
      os_types: f.osTypes,
      gpu_type: f.gpuType || null,
      min_price: f.minPrice,
      max_price: f.maxPrice !== null && f.maxPrice > 0 ? f.maxPrice : null,
      min_ram: f.minRam,
      min_storage: f.minStorage,
      sort_by: f.sortBy,
    };

    try {
      const res = await this.productService.getProducts(query);
      this.products.set(res.items);
      this.total.set(res.total);
    } catch (err) {
      this.error.set(extractApiErrorMessage(err, 'Failed to load product catalog.'));
    } finally {
      this.loading.set(false);
    }
  }

  onSearchInput(value: string): void {
    this.filters.update((f) => ({ ...f, search: value, page: 1 }));
    if (this.searchDebounceTimer) {
      clearTimeout(this.searchDebounceTimer);
    }
    this.searchDebounceTimer = setTimeout(() => {
      void this.fetchProducts();
    }, 350);
  }

  setDeviceType(deviceType: DeviceType | ''): void {
    this.filters.update((f) => ({ ...f, deviceType, page: 1 }));
    void this.fetchProducts();
  }

  setGpuType(gpuType: GPUType | ''): void {
    this.filters.update((f) => ({ ...f, gpuType, page: 1 }));
    void this.fetchProducts();
  }

  setSortBy(sortBy: ProductSortBy): void {
    this.filters.update((f) => ({ ...f, sortBy, page: 1 }));
    void this.fetchProducts();
  }

  setMinRam(raw: number | null): void {
    this.filters.update((f) => ({ ...f, minRam: raw, page: 1 }));
    void this.fetchProducts();
  }

  setMinStorage(raw: number | null): void {
    this.filters.update((f) => ({ ...f, minStorage: raw, page: 1 }));
    void this.fetchProducts();
  }

  setMinPrice(raw: string | number | null): void {
    const val = raw === '' || raw === null ? null : Number(raw);
    this.filters.update((f) => ({
      ...f,
      minPrice: val !== null && Number.isFinite(val) && val >= 0 ? val : null,
      page: 1,
    }));
  }

  setMaxPrice(raw: string | number | null): void {
    const val = raw === '' || raw === null ? null : Number(raw);
    this.filters.update((f) => ({
      ...f,
      maxPrice: val !== null && Number.isFinite(val) && val > 0 ? val : null,
      page: 1,
    }));
  }

  applyPriceRange(): void {
    void this.fetchProducts();
  }

  toggleListFilter(
    key: 'brands' | 'cpuBrands' | 'gpuBrands' | 'osTypes',
    value: string
  ): void {
    this.filters.update((f) => {
      const current = f[key];
      const next = current.includes(value)
        ? current.filter((item) => item !== value)
        : [...current, value];
      return { ...f, [key]: next, page: 1 };
    });
    void this.fetchProducts();
  }

  resetFilters(): void {
    this.priceError.set(null);
    this.filters.set(createDefaultFilters());
    void this.fetchProducts();
  }

  goToPage(page: number): void {
    const maxPage = this.totalPages();
    if (page < 1 || page > maxPage || page === this.filters().page) {
      return;
    }
    this.filters.update((f) => ({ ...f, page }));
    void this.fetchProducts();
    const resultsEl = this.resultsAreaRef?.nativeElement;
    if (resultsEl && resultsEl.scrollHeight > resultsEl.clientHeight) {
      resultsEl.scrollTo({ top: 0, behavior: 'smooth' });
    } else if (typeof window !== 'undefined') {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  }

  toggleMobileFilters(): void {
    this.mobileFiltersOpen.update((open) => !open);
  }

  onCompareLimitReached(): void {
    this.compareNotice.set('You can compare up to 4 computers at a time.');
  }

  onFeedbackError(err: unknown): void {
    this.actionError.set(extractApiErrorMessage(err, 'Failed to save feedback. Please try again.'));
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
}
