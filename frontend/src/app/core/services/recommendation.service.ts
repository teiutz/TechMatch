import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { RecommendationResponse, RecommendedProduct } from '../models/api.models';
import { API_BASE_URL } from './api-config';
import { SessionService } from './session.service';

@Injectable({ providedIn: 'root' })
export class RecommendationService {
  private readonly http = inject(HttpClient);
  private readonly apiBaseUrl = inject(API_BASE_URL);
  private readonly sessionService = inject(SessionService);

  async getRecommendations(topN = 10): Promise<RecommendationResponse> {
    await this.sessionService.ensureSession();
    const params = new HttpParams().set('top_n', String(topN));
    return firstValueFrom(
      this.http.get<RecommendationResponse>(`${this.apiBaseUrl}/api/recommendations`, {
        params,
      })
    );
  }

  getDisplayScore(product: RecommendedProduct): number | null {
    return product.hybrid_score ?? product.kb_score ?? product.cb_score ?? null;
  }

  formatScoreLabel(score: number | null): string {
    if (score === null) {
      return 'Not available';
    }
    return `${Math.round(score * 100)}%`;
  }
}
