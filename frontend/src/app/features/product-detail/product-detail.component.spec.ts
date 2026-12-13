import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { ActivatedRoute, convertToParamMap, provideRouter } from '@angular/router';
import { of } from 'rxjs';
import { Product, RecommendedProduct } from '../../core/models/api.models';
import { InteractionService } from '../../core/services/interaction.service';
import { ProductService } from '../../core/services/product.service';
import { SessionService } from '../../core/services/session.service';
import { ProductDetailComponent } from './product-detail.component';

const MOCK_DESKTOP: Product = {
  product_id: 42,
  product_name: 'Workstation Pro X',
  brand: 'dell',
  device_type: 'Desktop',
  device_category: 'Workstation',
  price_ron: 8200,
  price_currency: 'RON',
  cpu_brand: 'Intel',
  cpu_family: 'Core i7',
  cpu_series: '14th Gen',
  cpu_model: '14700K',
  cpu_core_count_resolved: 20,
  cpu_benchmark_score: 52000,
  cpu_benchmark_match_type: 'exact',
  gpu_brand: 'NVIDIA',
  gpu_series: 'RTX',
  gpu_model: 'RTX 4070',
  gpu_type: 'dedicated',
  gpu_variant: 'Desktop',
  gpu_vram_gb: 12,
  has_dedicated_gpu: 1,
  gpu_benchmark_score: 26000,
  gpu_benchmark_match_type: 'exact',
  ram_gb: 32,
  ram_type: 'DDR5',
  storage_gb: 2000,
  operating_system: 'Windows 11 Pro',
  os_type: 'Windows',
  display_width_px: null,
  display_height_px: null,
  display_size_inch: null,
  display_megapixels: null,
  weight_kg: null,
  weight_type: null,
  retailer: null,
  product_url: null,
  availability: 'In Stock',
  warranty_years: 3,
  source_dataset: 'desktops',
};

const MOCK_SIMILAR: RecommendedProduct = {
  ...MOCK_DESKTOP,
  product_id: 43,
  product_name: 'Workstation Pro S',
  kb_score: null,
  cb_score: 0.94,
  hybrid_score: null,
  recommendation_method: 'content_based',
  explanations: ['Similar CPU and GPU performance tier.'],
};

describe('ProductDetailComponent', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ProductDetailComponent],
      providers: [
        provideRouter([]),
        provideHttpClient(),
        provideHttpClientTesting(),
        {
          provide: ActivatedRoute,
          useValue: {
            paramMap: of(convertToParamMap({ id: '42' })),
          },
        },
        {
          provide: SessionService,
          useValue: {
            ensureSession: async () => ({ session_id: 's1', created_at: '2026-01-01T00:00:00Z' }),
            sessionId: () => 's1',
          },
        },
        {
          provide: InteractionService,
          useValue: {
            loaded: () => true,
            loadInteractions: async () => [],
            getInteraction: () => null,
            isPending: () => false,
          },
        },
        {
          provide: ProductService,
          useValue: {
            getProduct: async () => MOCK_DESKTOP,
            getSimilarProducts: async () => ({ items: [MOCK_SIMILAR], total: 1 }),
          },
        },
      ],
    }).compileComponents();
  });

  it('renders product specifications and similar products with similarity score', async () => {
    const fixture = TestBed.createComponent(ProductDetailComponent);
    fixture.detectChanges();
    await new Promise((resolve) => setTimeout(resolve, 0));
    fixture.detectChanges();

    const el = fixture.nativeElement as HTMLElement;
    expect(el.textContent).toContain('Workstation Pro X');
    expect(el.textContent).toContain('8,200 RON');
    expect(el.textContent).toContain('2 TB');
    expect(el.textContent).toContain('Similar Desktops');
    expect(el.textContent).toContain('Workstation Pro S');
    expect(el.textContent).toContain('94%');
  });
});
