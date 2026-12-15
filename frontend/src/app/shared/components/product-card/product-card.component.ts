import { Component, EventEmitter, Input, Output, computed, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import {
  InteractionType,
  Product,
  RecommendationMethod,
  RecommendedProduct,
} from '../../../core/models/api.models';
import { CompareService } from '../../../core/services/compare.service';
import {
  formatBrandLabel,
  formatPriceRon,
  formatStorage,
} from '../../../core/services/error-utils';
import { FeedbackButtonsComponent } from '../feedback-buttons/feedback-buttons.component';

@Component({
  selector: 'app-product-card',
  standalone: true,
  imports: [RouterLink, FeedbackButtonsComponent],
  templateUrl: './product-card.component.html',
  styleUrl: './product-card.component.css',
})
export class ProductCardComponent {
  private readonly compareService = inject(CompareService);

  @Input({ required: true }) product!: Product | RecommendedProduct;
  @Input() scoreMode: 'match' | 'similarity' | 'none' = 'none';
  @Input() showExplanations = true;

  @Output() feedbackChanged = new EventEmitter<InteractionType | null>();
  @Output() feedbackError = new EventEmitter<unknown>();
  @Output() compareLimitReached = new EventEmitter<void>();

  readonly explanationsExpanded = signal(false);

  readonly isCompared = computed(() =>
    this.compareService.isCompared(this.product.product_id)
  );

  get recommendedProduct(): RecommendedProduct | null {
    return 'recommendation_method' in this.product ? this.product : null;
  }

  get displayScore(): number | null {
    const rec = this.recommendedProduct;
    if (!rec || this.scoreMode === 'none') {
      return null;
    }
    if (this.scoreMode === 'similarity') {
      return rec.cb_score ?? null;
    }
    return rec.hybrid_score ?? rec.kb_score ?? rec.cb_score ?? null;
  }

  get scoreLabelText(): string {
    return this.scoreMode === 'similarity' ? 'Similarity score' : 'Match score';
  }

  get formattedScore(): string {
    const score = this.displayScore;
    if (score === null) {
      return 'Not available';
    }
    return `${Math.round(score * 100)}%`;
  }

  get methodLabel(): string | null {
    const method: RecommendationMethod | undefined = this.recommendedProduct?.recommendation_method;
    if (!method) {
      return null;
    }
    switch (method) {
      case 'knowledge_based':
        return 'Knowledge-Based';
      case 'hybrid':
        return 'Hybrid';
      case 'content_based':
        return 'Content-Based';
    }
  }

  get explanations(): string[] {
    return this.recommendedProduct?.explanations ?? [];
  }

  get brandLabel(): string {
    return formatBrandLabel(this.product.brand);
  }

  get priceLabel(): string {
    return formatPriceRon(this.product.price_ron);
  }

  get storageLabel(): string {
    return formatStorage(this.product.storage_gb);
  }

  get cpuLabel(): string {
    const parts = [this.product.cpu_brand, this.product.cpu_family, this.product.cpu_model]
      .filter((p) => p && p.toLowerCase() !== 'unknown');
    return parts.length > 0 ? parts.join(' ') : this.product.cpu_model || 'Not available';
  }

  get gpuLabel(): string {
    if (this.product.gpu_model && this.product.gpu_model.toLowerCase() !== 'unknown') {
      const vram = this.product.gpu_vram_gb ? ` (${this.product.gpu_vram_gb} GB)` : '';
      return `${this.product.gpu_brand} ${this.product.gpu_model}${vram}`.trim();
    }
    return this.product.gpu_type === 'integrated' ? 'Integrated Graphics' : 'Not available';
  }

  toggleExplanations(): void {
    this.explanationsExpanded.update((v) => !v);
  }

  onToggleCompare(): void {
    const result = this.compareService.toggleCompare(this.product);
    if (result.limitReached) {
      this.compareLimitReached.emit();
    }
  }
}
