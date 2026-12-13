import { HttpClient } from '@angular/common/http';
import { Injectable, computed, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { InteractionResponse, InteractionType } from '../models/api.models';
import { API_BASE_URL } from './api-config';
import { SessionService } from './session.service';

@Injectable({ providedIn: 'root' })
export class InteractionService {
  private readonly http = inject(HttpClient);
  private readonly apiBaseUrl = inject(API_BASE_URL);
  private readonly sessionService = inject(SessionService);

  readonly interactions = signal<InteractionResponse[]>([]);
  readonly pendingProductIds = signal<Set<number>>(new Set());
  readonly loaded = signal(false);

  readonly interactionMap = computed(() => {
    const map = new Map<number, InteractionType>();
    for (const item of this.interactions()) {
      map.set(item.product_id, item.interaction_type);
    }
    return map;
  });

  readonly likedCount = computed(
    () => this.interactions().filter((item) => item.interaction_type === 'like').length
  );

  readonly dislikedCount = computed(
    () => this.interactions().filter((item) => item.interaction_type === 'dislike').length
  );

  getInteraction(productId: number): InteractionType | null {
    return this.interactionMap().get(productId) ?? null;
  }

  isPending(productId: number): boolean {
    return this.pendingProductIds().has(productId);
  }

  async loadInteractions(): Promise<InteractionResponse[]> {
    await this.sessionService.ensureSession();
    if (!this.sessionService.sessionId()) {
      return [];
    }
    const items = await firstValueFrom(
      this.http.get<InteractionResponse[]>(`${this.apiBaseUrl}/api/interactions`)
    );
    this.interactions.set(items);
    this.loaded.set(true);
    return items;
  }

  async toggleInteraction(
    productId: number,
    targetType: InteractionType
  ): Promise<InteractionType | null> {
    if (this.isPending(productId)) {
      return this.getInteraction(productId);
    }

    await this.sessionService.ensureSession();

    const currentType = this.getInteraction(productId);
    this.setPending(productId, true);

    try {
      if (currentType === targetType) {
        await firstValueFrom(
          this.http.delete(`${this.apiBaseUrl}/api/interactions/${productId}`)
        );
        this.interactions.update((items) =>
          items.filter((item) => item.product_id !== productId)
        );
        return null;
      }

      const saved = await firstValueFrom(
        this.http.put<InteractionResponse>(
          `${this.apiBaseUrl}/api/interactions/${productId}`,
          { interaction_type: targetType }
        )
      );
      this.interactions.update((items) => {
        const filtered = items.filter((item) => item.product_id !== productId);
        return [saved, ...filtered];
      });
      return saved.interaction_type;
    } finally {
      this.setPending(productId, false);
    }
  }

  async removeInteraction(productId: number): Promise<void> {
    if (this.isPending(productId)) {
      return;
    }

    await this.sessionService.ensureSession();
    this.setPending(productId, true);

    try {
      await firstValueFrom(
        this.http.delete(`${this.apiBaseUrl}/api/interactions/${productId}`)
      );
      this.interactions.update((items) =>
        items.filter((item) => item.product_id !== productId)
      );
    } finally {
      this.setPending(productId, false);
    }
  }

  clearLocalState(): void {
    this.interactions.set([]);
    this.pendingProductIds.set(new Set());
    this.loaded.set(false);
  }

  private setPending(productId: number, pending: boolean): void {
    this.pendingProductIds.update((current) => {
      const next = new Set(current);
      if (pending) {
        next.add(productId);
      } else {
        next.delete(productId);
      }
      return next;
    });
  }
}
