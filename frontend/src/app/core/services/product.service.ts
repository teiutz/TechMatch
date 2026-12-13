import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import {
  Product,
  ProductFilterOptions,
  ProductListResponse,
  ProductQueryParams,
  RecommendationResponse,
} from '../models/api.models';
import { API_BASE_URL } from './api-config';

@Injectable({ providedIn: 'root' })
export class ProductService {
  private readonly http = inject(HttpClient);
  private readonly apiBaseUrl = inject(API_BASE_URL);

  readonly filterOptions = signal<ProductFilterOptions | null>(null);

  async getProducts(query: ProductQueryParams = {}): Promise<ProductListResponse> {
    let params = new HttpParams();

    if (query.page !== undefined) {
      params = params.set('page', String(query.page));
    }
    if (query.page_size !== undefined) {
      params = params.set('page_size', String(query.page_size));
    }
    if (query.search && query.search.trim().length > 0) {
      params = params.set('search', query.search.trim());
    }
    if (query.device_type) {
      params = params.set('device_type', query.device_type);
    }
    if (query.min_price !== undefined && query.min_price !== null) {
      params = params.set('min_price', String(query.min_price));
    }
    if (query.max_price !== undefined && query.max_price !== null) {
      params = params.set('max_price', String(query.max_price));
    }
    if (query.min_ram !== undefined && query.min_ram !== null) {
      params = params.set('min_ram', String(query.min_ram));
    }
    if (query.min_storage !== undefined && query.min_storage !== null) {
      params = params.set('min_storage', String(query.min_storage));
    }
    if (query.gpu_type) {
      params = params.set('gpu_type', query.gpu_type);
    }
    if (query.sort_by) {
      params = params.set('sort_by', query.sort_by);
    }

    for (const brand of query.brands ?? []) {
      params = params.append('brands', brand);
    }
    for (const cpuBrand of query.cpu_brands ?? []) {
      params = params.append('cpu_brands', cpuBrand);
    }
    for (const gpuBrand of query.gpu_brands ?? []) {
      params = params.append('gpu_brands', gpuBrand);
    }
    for (const osType of query.os_types ?? []) {
      params = params.append('os_types', osType);
    }

    return firstValueFrom(
      this.http.get<ProductListResponse>(`${this.apiBaseUrl}/api/products`, { params })
    );
  }

  async getFilterOptions(forceRefresh = false): Promise<ProductFilterOptions> {
    const cached = this.filterOptions();
    if (cached && !forceRefresh) {
      return cached;
    }
    const options = await firstValueFrom(
      this.http.get<ProductFilterOptions>(`${this.apiBaseUrl}/api/products/filters`)
    );
    this.filterOptions.set(options);
    return options;
  }

  async getProduct(productId: number): Promise<Product> {
    return firstValueFrom(
      this.http.get<Product>(`${this.apiBaseUrl}/api/products/${productId}`)
    );
  }

  async getSimilarProducts(productId: number, topN = 6): Promise<RecommendationResponse> {
    const params = new HttpParams().set('top_n', String(topN));
    return firstValueFrom(
      this.http.get<RecommendationResponse>(
        `${this.apiBaseUrl}/api/products/${productId}/similar`,
        { params }
      )
    );
  }
}
