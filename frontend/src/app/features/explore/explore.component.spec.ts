import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { ActivatedRoute, Router, convertToParamMap, provideRouter } from '@angular/router';
import { ProductFilterOptions } from '../../core/models/api.models';
import { InteractionService } from '../../core/services/interaction.service';
import { ProductService } from '../../core/services/product.service';
import { SessionService } from '../../core/services/session.service';
import { ExploreComponent } from './explore.component';

const MOCK_FILTERS: ProductFilterOptions = {
  device_types: ['Laptop', 'Desktop'],
  brands: ['lenovo', 'asus'],
  cpu_brands: ['Intel', 'AMD'],
  gpu_brands: ['NVIDIA', 'AMD'],
  gpu_types: ['integrated', 'dedicated'],
  os_types: ['Windows', 'Linux'],
  ram_options: [8, 16, 32],
  storage_options: [512, 1000],
  min_price: 1500,
  max_price: 15000,
};

describe('ExploreComponent', () => {
  let getProductsSpy: ReturnType<typeof vi.fn>;

  beforeEach(async () => {
    getProductsSpy = vi.fn().mockResolvedValue({
      items: [],
      total: 0,
      page: 1,
      page_size: 20,
    });

    await TestBed.configureTestingModule({
      imports: [ExploreComponent],
      providers: [
        provideRouter([]),
        provideHttpClient(),
        provideHttpClientTesting(),
        {
          provide: ActivatedRoute,
          useValue: {
            snapshot: {
              queryParamMap: convertToParamMap({ page: '3' }),
            },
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
            loadInteractions: async () => [],
          },
        },
        {
          provide: ProductService,
          useValue: {
            getFilterOptions: async () => MOCK_FILTERS,
            getProducts: getProductsSpy,
          },
        },
      ],
    }).compileComponents();

    const router = TestBed.inject(Router);
    vi.spyOn(router, 'navigate').mockResolvedValue(true);
  });

  it('resets page to 1 when changing a filter and shows empty state', async () => {
    const fixture = TestBed.createComponent(ExploreComponent);
    await fixture.componentInstance.ngOnInit();
    fixture.detectChanges();

    expect(fixture.componentInstance.filters().page).toBe(3);

    fixture.componentInstance.setDeviceType('Laptop');
    await Promise.resolve();

    expect(fixture.componentInstance.filters().page).toBe(1);
    expect(getProductsSpy).toHaveBeenLastCalledWith(
      expect.objectContaining({ device_type: 'Laptop', page: 1 })
    );

    const el = fixture.nativeElement as HTMLElement;
    expect(el.textContent).toContain('No computers match your filters');
    expect(el.textContent).toContain('Reset Filters');
  });
});
