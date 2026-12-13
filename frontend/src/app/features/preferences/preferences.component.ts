import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { InteractionType, Product } from '../../core/models/api.models';
import {
  extractApiErrorMessage,
  formatBrandLabel,
  formatPriceRon,
  formatStorage,
} from '../../core/services/error-utils';
import { InteractionService } from '../../core/services/interaction.service';
import { PreferencesService } from '../../core/services/preferences.service';
import { ProductService } from '../../core/services/product.service';
import { SessionService } from '../../core/services/session.service';
import { ErrorBannerComponent } from '../../shared/components/error-banner/error-banner.component';
import { megapixelToResolution } from '../questionnaire/questionnaire.helpers';

interface FeedbackItemView {
  product_id: number;
  interaction_type: InteractionType;
  updated_at: string;
  product: Product | null;
}

@Component({
  selector: 'app-preferences',
  standalone: true,
  imports: [RouterLink, ErrorBannerComponent],
  templateUrl: './preferences.component.html',
  styleUrl: './preferences.component.css',
})
export class PreferencesComponent implements OnInit {
  private readonly sessionService = inject(SessionService);
  private readonly preferencesService = inject(PreferencesService);
  private readonly interactionService = inject(InteractionService);
  private readonly productService = inject(ProductService);
  private readonly router = inject(Router);

  readonly loading = signal(true);
  readonly error = signal<string | null>(null);
  readonly resetConfirm = signal(false);
  readonly resetting = signal(false);
  readonly resetSuccess = signal(false);

  readonly preferences = this.preferencesService.preferences;
  readonly sessionId = this.sessionService.sessionId;
  readonly feedbackItems = signal<FeedbackItemView[]>([]);

  readonly workloadsList = computed(() => {
    const prefs = this.preferences();
    if (!prefs) return [];
    return Object.entries(prefs.workloads ?? {});
  });

  async ngOnInit(): Promise<void> {
    await this.loadAll();
  }

  async loadAll(): Promise<void> {
    this.loading.set(true);
    this.error.set(null);

    try {
      await this.sessionService.ensureSession();
      const [, interactions] = await Promise.all([
        this.preferencesService.loadPreferences(),
        this.interactionService.loadInteractions(),
      ]);

      const hydrated = await Promise.all(
        interactions.map(async (item) => {
          try {
            const product = await this.productService.getProduct(item.product_id);
            return { ...item, product };
          } catch {
            return { ...item, product: null };
          }
        })
      );

      this.feedbackItems.set(hydrated);
    } catch (err) {
      this.error.set(extractApiErrorMessage(err, 'Unable to load preferences and feedback.'));
    } finally {
      this.loading.set(false);
    }
  }

  async removeFeedback(productId: number): Promise<void> {
    try {
      await this.interactionService.removeInteraction(productId);
      this.feedbackItems.update((items) =>
        items.filter((item) => item.product_id !== productId)
      );
    } catch (err) {
      this.error.set(extractApiErrorMessage(err, 'Failed to remove feedback.'));
    }
  }

  async switchFeedback(productId: number, targetType: InteractionType): Promise<void> {
    try {
      const updated = await this.interactionService.toggleInteraction(productId, targetType);
      if (updated === null) {
        this.feedbackItems.update((items) =>
          items.filter((item) => item.product_id !== productId)
        );
      } else {
        this.feedbackItems.update((items) =>
          items.map((item) =>
            item.product_id === productId ? { ...item, interaction_type: updated } : item
          )
        );
      }
    } catch (err) {
      this.error.set(extractApiErrorMessage(err, 'Failed to update feedback.'));
    }
  }

  promptReset(): void {
    this.resetConfirm.set(true);
    this.resetSuccess.set(false);
  }

  cancelReset(): void {
    this.resetConfirm.set(false);
  }

  async confirmResetProfile(): Promise<void> {
    this.resetting.set(true);
    this.error.set(null);

    try {
      await this.sessionService.resetSession();
      this.preferencesService.clearLocalState();
      this.interactionService.clearLocalState();
      this.feedbackItems.set([]);
      this.resetConfirm.set(false);
      this.resetSuccess.set(true);
    } catch (err) {
      this.error.set(extractApiErrorMessage(err, 'Could not reset profile.'));
    } finally {
      this.resetting.set(false);
    }
  }

  async goToQuestionnaire(): Promise<void> {
    await this.router.navigate(['/questionnaire']);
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

  formatFlex(flex: number | undefined): string {
    return `${Math.round((flex ?? 0) * 100)}%`;
  }

  formatRequiredResolution(mp: number | null | undefined): string {
    return megapixelToResolution(mp) ?? 'Not set';
  }
}
