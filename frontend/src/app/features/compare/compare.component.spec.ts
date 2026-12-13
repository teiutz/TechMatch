import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { Product } from '../../core/models/api.models';
import { CompareService } from '../../core/services/compare.service';
import { InteractionService } from '../../core/services/interaction.service';
import { SessionService } from '../../core/services/session.service';
import { CompareComponent } from './compare.component';

const PRODUCT_A: Product = {
  product_id: 1,
  product_name: 'Laptop Alpha',
  brand: 'lenovo',
  device_type: 'Laptop',
  device_category: null,
  price_ron: 4000,
  price_currency: 'RON',
  cpu_brand: 'AMD',
  cpu_family: 'Ryzen 7',
  cpu_series: '7000',
  cpu_model: '7735HS',
  cpu_core_count_resolved: 8,
  cpu_benchmark_score: 24000,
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
  ram_gb: 16,
  ram_type: 'DDR5',
  storage_gb: 512,
  operating_system: 'Windows 11',
  os_type: 'Windows',
  display_width_px: 1920,
  display_height_px: 1080,
  display_size_inch: 15.6,
  display_megapixels: 2.0736,
  weight_kg: 2.1,
  weight_type: null,
  retailer: null,
  product_url: null,
  availability: null,
  warranty_years: 2,
  source_dataset: 'laptops',
};

const PRODUCT_B: Product = {
  ...PRODUCT_A,
  product_id: 2,
  product_name: 'Laptop Beta',
  price_ron: 6500,
  cpu_benchmark_score: 30000,
  gpu_benchmark_score: 19000,
  ram_gb: 32,
  storage_gb: 1000,
};

describe('CompareComponent', () => {
  it('computes best price, CPU, GPU, RAM, and storage across compared items', async () => {
    const itemsSig = signal<Product[]>([PRODUCT_A, PRODUCT_B]);

    await TestBed.configureTestingModule({
      imports: [CompareComponent],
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
          provide: InteractionService,
          useValue: {
            loaded: () => true,
            loadInteractions: async () => [],
            getInteraction: () => null,
            isPending: () => false,
          },
        },
        {
          provide: CompareService,
          useValue: {
            items: itemsSig.asReadonly(),
            ensureHydrated: async () => itemsSig(),
            removeProduct: vi.fn(),
            clear: vi.fn(),
          },
        },
      ],
    }).compileComponents();

    const fixture = TestBed.createComponent(CompareComponent);
    fixture.detectChanges();
    await new Promise((resolve) => setTimeout(resolve, 0));
    fixture.detectChanges();

    const comp = fixture.componentInstance;
    expect(comp.lowestPrice()).toBe(4000);
    expect(comp.bestCpuScore()).toBe(30000);
    expect(comp.bestGpuScore()).toBe(19000);
    expect(comp.bestRam()).toBe(32);
    expect(comp.bestStorage()).toBe(1000);

    const el = fixture.nativeElement as HTMLElement;
    expect(el.textContent).toContain('Laptop Alpha');
    expect(el.textContent).toContain('Laptop Beta');
    expect(el.querySelectorAll('.highlight-best').length).toBe(5);
  });
});
