import { Component, OnDestroy, OnInit, computed, inject, signal } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { Subscription } from 'rxjs';
import { Product, RecommendedProduct } from '../../core/models/api.models';
import { CompareService } from '../../core/services/compare.service';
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
import { FeedbackButtonsComponent } from '../../shared/components/feedback-buttons/feedback-buttons.component';
import { ProductCardComponent } from '../../shared/components/product-card/product-card.component';
import { SkeletonCardComponent } from '../../shared/components/skeleton-card/skeleton-card.component';

@Component({
  selector: 'app-product-detail',
  standalone: true,
  imports: [
    RouterLink,
    FeedbackButtonsComponent,
    ProductCardComponent,
    SkeletonCardComponent,
    ErrorBannerComponent,
  ],
  templateUrl: './product-detail.component.html',
  styleUrl: './product-detail.component.css',
})
export class ProductDetailComponent implements OnInit, OnDestroy {
  private readonly route = inject(ActivatedRoute);
  private readonly productService = inject(ProductService);
  private readonly compareService = inject(CompareService);
  private readonly sessionService = inject(SessionService);
  private readonly interactionService = inject(InteractionService);

  private paramSub: Subscription | null = null;
  private currentProductId: number | null = null;

  readonly loading = signal(true);
  readonly similarLoading = signal(true);
  readonly error = signal<string | null>(null);
  readonly similarError = signal<string | null>(null);
  readonly compareNotice = signal<string | null>(null);

  readonly product = signal<Product | null>(null);
  readonly similarProducts = signal<RecommendedProduct[]>([]);

  readonly skeletons = [1, 2, 3];
  protected readonly Math = Math;

  readonly isCompared = computed(() => {
    const p = this.product();
    return p ? this.compareService.isCompared(p.product_id) : false;
  });

  async ngOnInit(): Promise<void> {
    await this.sessionService.ensureSession();
    if (this.sessionService.sessionId() && !this.interactionService.loaded()) {
      await this.interactionService.loadInteractions().catch(() => []);
    }

    this.paramSub = this.route.paramMap.subscribe((params) => {
      const id = Number(params.get('id'));
      if (!Number.isInteger(id) || id <= 0) {
        this.loading.set(false);
        this.error.set('Invalid product ID.');
        return;
      }
      this.currentProductId = id;
      void this.loadProductAndSimilar(id);
    });
  }

  ngOnDestroy(): void {
    this.paramSub?.unsubscribe();
  }

  async reload(): Promise<void> {
    if (this.currentProductId) {
      await this.loadProductAndSimilar(this.currentProductId);
    }
  }

  private async loadProductAndSimilar(productId: number): Promise<void> {
    this.loading.set(true);
    this.similarLoading.set(true);
    this.error.set(null);
    this.similarError.set(null);
    this.compareNotice.set(null);

    if (typeof window !== 'undefined') {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    try {
      const details = await this.productService.getProduct(productId);
      this.product.set(details);
    } catch (err) {
      this.product.set(null);
      this.error.set(extractApiErrorMessage(err, 'Unable to load product details.'));
      this.loading.set(false);
      this.similarLoading.set(false);
      return;
    }

    this.loading.set(false);

    try {
      const similar = await this.productService.getSimilarProducts(productId, 6);
      this.similarProducts.set(similar.items);
    } catch (err) {
      this.similarError.set(extractApiErrorMessage(err, 'Unable to load similar products.'));
    } finally {
      this.similarLoading.set(false);
    }
  }

  onToggleCompare(): void {
    const p = this.product();
    if (!p) return;
    const res = this.compareService.toggleCompare(p);
    if (res.limitReached) {
      this.onCompareLimitReached();
    } else {
      this.compareNotice.set(null);
    }
  }

  onCompareLimitReached(): void {
    this.compareNotice.set('You can compare up to 4 computers at a time.');
  }

  formatBrand(value: string): string {
    return formatBrandLabel(value);
  }

  formatPrice(amount: number): string {
    return formatPriceRon(amount);
  }

  formatStorageLabel(gb: number): string {
    return formatStorage(gb);
  }

  displayOrNa(value: string | number | null | undefined, suffix = ''): string {
    if (value === null || value === undefined || value === '' || String(value).toLowerCase() === 'unknown') {
      return 'Not available';
    }
    return `${value}${suffix}`;
  }
}
