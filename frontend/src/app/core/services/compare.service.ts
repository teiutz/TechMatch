import { isPlatformBrowser } from '@angular/common';
import { Injectable, PLATFORM_ID, computed, inject, signal } from '@angular/core';
import { Product } from '../models/api.models';
import { COMPARE_STORAGE_KEY } from './api-config';
import { ProductService } from './product.service';

export const MAX_COMPARE_ITEMS = 4;

@Injectable({ providedIn: 'root' })
export class CompareService {
  private readonly platformId = inject(PLATFORM_ID);
  private readonly productService = inject(ProductService);

  private readonly _items = signal<Product[]>([]);
  private readonly _storedIds = signal<number[]>(this.readStoredIds());
  private readonly _hydrated = signal(false);

  readonly items = this._items.asReadonly();
  readonly storedIds = this._storedIds.asReadonly();
  readonly count = computed(() =>
    this._items().length > 0 ? this._items().length : this._storedIds().length
  );
  readonly isFull = computed(() => this.count() >= MAX_COMPARE_ITEMS);

  isCompared(productId: number): boolean {
    return this._storedIds().includes(productId);
  }

  toggleCompare(product: Product): { added: boolean; limitReached: boolean } {
    if (this.isCompared(product.product_id)) {
      this.removeProduct(product.product_id);
      return { added: false, limitReached: false };
    }

    if (this.count() >= MAX_COMPARE_ITEMS) {
      return { added: false, limitReached: true };
    }

    this._items.update((list) => [...list, product]);
    this.updateStoredIds([...this._storedIds(), product.product_id]);
    return { added: true, limitReached: false };
  }

  addProduct(product: Product): boolean {
    if (this.isCompared(product.product_id) || this.count() >= MAX_COMPARE_ITEMS) {
      return false;
    }
    this._items.update((list) => [...list, product]);
    this.updateStoredIds([...this._storedIds(), product.product_id]);
    return true;
  }

  removeProduct(productId: number): void {
    this._items.update((list) => list.filter((p) => p.product_id !== productId));
    this.updateStoredIds(this._storedIds().filter((id) => id !== productId));
  }

  clear(): void {
    this._items.set([]);
    this.updateStoredIds([]);
  }

  async ensureHydrated(): Promise<Product[]> {
    const ids = this._storedIds();
    if (ids.length === 0) {
      this._items.set([]);
      this._hydrated.set(true);
      return [];
    }

    const existingMap = new Map(this._items().map((p) => [p.product_id, p]));
    const missingIds = ids.filter((id) => !existingMap.has(id));

    if (missingIds.length === 0 && this._hydrated()) {
      return this._items();
    }

    const fetched = await Promise.all(
      missingIds.map(async (id) => {
        try {
          return await this.productService.getProduct(id);
        } catch {
          return null;
        }
      })
    );

    for (const product of fetched) {
      if (product) {
        existingMap.set(product.product_id, product);
      }
    }

    const ordered = ids
      .map((id) => existingMap.get(id))
      .filter((p): p is Product => p !== undefined);

    this._items.set(ordered);
    this.updateStoredIds(ordered.map((p) => p.product_id));
    this._hydrated.set(true);
    return ordered;
  }

  private readStoredIds(): number[] {
    if (!isPlatformBrowser(this.platformId)) {
      return [];
    }
    try {
      const raw = localStorage.getItem(COMPARE_STORAGE_KEY);
      if (!raw) {
        return [];
      }
      const parsed = JSON.parse(raw);
      if (!Array.isArray(parsed)) {
        return [];
      }
      return parsed
        .filter((id): id is number => typeof id === 'number' && Number.isInteger(id))
        .slice(0, MAX_COMPARE_ITEMS);
    } catch {
      return [];
    }
  }

  private updateStoredIds(ids: number[]): void {
    this._storedIds.set(ids);
    if (isPlatformBrowser(this.platformId)) {
      if (ids.length === 0) {
        localStorage.removeItem(COMPARE_STORAGE_KEY);
      } else {
        localStorage.setItem(COMPARE_STORAGE_KEY, JSON.stringify(ids));
      }
    }
  }
}
