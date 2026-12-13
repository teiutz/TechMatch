import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { RecommendedProduct } from '../../core/models/api.models';
import { extractApiErrorMessage } from '../../core/services/error-utils';
import { InteractionService } from '../../core/services/interaction.service';
import { PreferencesService } from '../../core/services/preferences.service';
import { RecommendationService } from '../../core/services/recommendation.service';
import { SessionService } from '../../core/services/session.service';
import { ErrorBannerComponent } from '../../shared/components/error-banner/error-banner.component';
import { ProductCardComponent } from '../../shared/components/product-card/product-card.component';
import { SkeletonCardComponent } from '../../shared/components/skeleton-card/skeleton-card.component';

@Component({
  selector: 'app-for-you',
  standalone: true,
  imports: [
    FormsModule,
    RouterLink,
    ProductCardComponent,
    SkeletonCardComponent,
    ErrorBannerComponent,
  ],
  templateUrl: './for-you.component.html',
  styleUrl: './for-you.component.css',
})
export class ForYouComponent implements OnInit {
  private readonly recommendationService = inject(RecommendationService);
  private readonly interactionService = inject(InteractionService);
  private readonly preferencesService = inject(PreferencesService);
  private readonly sessionService = inject(SessionService);
  private readonly router = inject(Router);

  readonly loading = signal(true);
  readonly refreshing = signal(false);
  readonly error = signal<string | null>(null);
  readonly compareNotice = signal<string | null>(null);
  readonly items = signal<RecommendedProduct[]>([]);
  readonly topN = signal(10);

  readonly likedCount = this.interactionService.likedCount;
  readonly dislikedCount = this.interactionService.dislikedCount;
  readonly hasHybridItems = computed(() =>
    this.items().some((item) => item.recommendation_method === 'hybrid')
  );

  readonly skeletons = [1, 2, 3, 4, 5, 6];

  async ngOnInit(): Promise<void> {
    await this.loadInitial();
  }

  async loadInitial(): Promise<void> {
    this.loading.set(true);
    this.error.set(null);

    try {
      await this.sessionService.ensureSession();
      await Promise.all([
        this.interactionService.loadInteractions(),
        this.preferencesService.loadPreferences(),
      ]);

      const response = await this.recommendationService.getRecommendations(this.topN());
      this.items.set(response.items);
    } catch (err) {
      if (err instanceof HttpErrorResponse && err.status === 409) {
        await this.router.navigate(['/questionnaire']);
        return;
      }
      this.error.set(extractApiErrorMessage(err, 'Unable to load recommendations.'));
    } finally {
      this.loading.set(false);
    }
  }

  async refreshRecommendations(): Promise<void> {
    this.refreshing.set(true);
    this.error.set(null);

    try {
      const response = await this.recommendationService.getRecommendations(this.topN());
      this.items.set(response.items);
    } catch (err) {
      if (err instanceof HttpErrorResponse && err.status === 409) {
        await this.router.navigate(['/questionnaire']);
        return;
      }
      this.error.set(extractApiErrorMessage(err, 'Failed to refresh recommendations.'));
    } finally {
      this.refreshing.set(false);
    }
  }

  async onTopNChange(value: number): Promise<void> {
    this.topN.set(Number(value));
    await this.refreshRecommendations();
  }

  onCompareLimitReached(): void {
    this.compareNotice.set('You can compare up to 4 computers at a time.');
  }
}
