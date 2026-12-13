import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Product } from '../../core/models/api.models';
import { CompareService } from '../../core/services/compare.service';
import {
  extractApiErrorMessage,
  formatBrandLabel,
  formatPriceRon,
  formatStorage,
} from '../../core/services/error-utils';
import { InteractionService } from '../../core/services/interaction.service';
import { SessionService } from '../../core/services/session.service';
import { ErrorBannerComponent } from '../../shared/components/error-banner/error-banner.component';
import { FeedbackButtonsComponent } from '../../shared/components/feedback-buttons/feedback-buttons.component';

@Component({
  selector: 'app-compare',
  standalone: true,
  imports: [RouterLink, FeedbackButtonsComponent, ErrorBannerComponent],
  templateUrl: './compare.component.html',
  styleUrl: './compare.component.css',
})
export class CompareComponent implements OnInit {
  private readonly compareService = inject(CompareService);
  private readonly sessionService = inject(SessionService);
  private readonly interactionService = inject(InteractionService);

  readonly loading = signal(true);
  readonly error = signal<string | null>(null);
  readonly products = this.compareService.items;

  readonly lowestPrice = computed(() => {
    const items = this.products();
    if (items.length < 2) return null;
    return Math.min(...items.map((p) => p.price_ron));
  });

  readonly bestCpuScore = computed(() => {
    const items = this.products();
    if (items.length < 2) return null;
    return Math.max(...items.map((p) => p.cpu_benchmark_score));
  });

  readonly bestGpuScore = computed(() => {
    const items = this.products();
    if (items.length < 2) return null;
    return Math.max(...items.map((p) => p.gpu_benchmark_score));
  });

  readonly bestRam = computed(() => {
    const items = this.products();
    if (items.length < 2) return null;
    return Math.max(...items.map((p) => p.ram_gb));
  });

  readonly bestStorage = computed(() => {
    const items = this.products();
    if (items.length < 2) return null;
    return Math.max(...items.map((p) => p.storage_gb));
  });

  async ngOnInit(): Promise<void> {
    await this.loadCompare();
  }

  async loadCompare(): Promise<void> {
    this.loading.set(true);
    this.error.set(null);

    try {
      await this.sessionService.ensureSession();
      if (this.sessionService.sessionId() && !this.interactionService.loaded()) {
        await this.interactionService.loadInteractions().catch(() => []);
      }
      await this.compareService.ensureHydrated();
    } catch (err) {
      this.error.set(extractApiErrorMessage(err, 'Failed to load compared computers.'));
    } finally {
      this.loading.set(false);
    }
  }

  remove(productId: number): void {
    this.compareService.removeProduct(productId);
  }

  clearAll(): void {
    this.compareService.clear();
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

  formatResolution(p: Product): string {
    if (p.display_width_px && p.display_height_px) {
      return `${p.display_width_px} × ${p.display_height_px}`;
    }
    return 'Not available';
  }

  roundScore(val: number): number {
    return Math.round(val);
  }
}
