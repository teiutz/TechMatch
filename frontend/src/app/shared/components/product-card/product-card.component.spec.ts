import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { RecommendedProduct } from '../../../core/models/api.models';
import { ProductCardComponent } from './product-card.component';

const MOCK_RECOMMENDED: RecommendedProduct = {
  product_id: 935,
  product_name: 'Lenovo IdeaPad Pro 5',
  brand: 'lenovo',
  device_type: 'Laptop',
  device_category: 'Ultrabook',
  price_ron: 5499,
  price_currency: 'RON',
  cpu_brand: 'AMD',
  cpu_family: 'Ryzen 7',
  cpu_series: '8000',
  cpu_model: '8845HS',
  cpu_core_count_resolved: 8,
  cpu_benchmark_score: 28000,
  cpu_benchmark_match_type: 'exact',
  gpu_brand: 'NVIDIA',
  gpu_series: 'RTX',
  gpu_model: 'RTX 4050',
  gpu_type: 'dedicated',
  gpu_variant: 'Laptop',
  gpu_vram_gb: 6,
  has_dedicated_gpu: 1,
  gpu_benchmark_score: 14000,
  gpu_benchmark_match_type: 'exact',
  ram_gb: 32,
  ram_type: 'LPDDR5x',
  storage_gb: 1000,
  operating_system: 'Windows 11 Home',
  os_type: 'Windows',
  display_width_px: 2880,
  display_height_px: 1800,
  display_size_inch: 16,
  display_megapixels: 5.184,
  weight_kg: 1.9,
  weight_type: 'Standard',
  retailer: 'DemoRetailer',
  product_url: null,
  availability: 'In Stock',
  warranty_years: 2,
  source_dataset: 'laptops',
  kb_score: 0.9,
  cb_score: 0.85,
  hybrid_score: 0.87,
  recommendation_method: 'hybrid',
  explanations: [
    'Within your specified budget.',
    'Meets your preferred RAM capacity with 32 GB.',
  ],
};

describe('ProductCardComponent', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ProductCardComponent],
      providers: [provideRouter([]), provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
  });

  it('renders product specs, hybrid match score, and expandable explanations', () => {
    const fixture = TestBed.createComponent(ProductCardComponent);
    fixture.componentInstance.product = MOCK_RECOMMENDED;
    fixture.componentInstance.scoreMode = 'match';
    fixture.detectChanges();

    const el = fixture.nativeElement as HTMLElement;
    expect(el.textContent).toContain('Lenovo IdeaPad Pro 5');
    expect(el.textContent).toContain('5,499 RON');
    expect(el.textContent).toContain('87%');
    expect(el.textContent).toContain('Hybrid');

    const toggleBtn = el.querySelector('.explanations-toggle') as HTMLButtonElement;
    expect(toggleBtn).toBeTruthy();
    toggleBtn.click();
    fixture.detectChanges();

    expect(el.textContent).toContain('Within your specified budget.');
  });

  it('renders similarity score from cb_score', () => {
    const fixture = TestBed.createComponent(ProductCardComponent);
    fixture.componentInstance.product = {
      ...MOCK_RECOMMENDED,
      hybrid_score: null,
      kb_score: null,
      cb_score: 0,
      recommendation_method: 'content_based',
    };
    fixture.componentInstance.scoreMode = 'similarity';
    fixture.detectChanges();

    const el = fixture.nativeElement as HTMLElement;
    expect(el.textContent).toContain('Similarity score');
    expect(el.textContent).toContain('0%');
  });
});
