import { HttpClient } from '@angular/common/http';
import { Injectable, computed, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { PreferenceOptionsResponse, PreferencesRequest } from '../models/api.models';
import { API_BASE_URL } from './api-config';
import { SessionService } from './session.service';

@Injectable({ providedIn: 'root' })
export class PreferencesService {
  private readonly http = inject(HttpClient);
  private readonly apiBaseUrl = inject(API_BASE_URL);
  private readonly sessionService = inject(SessionService);

  readonly options = signal<PreferenceOptionsResponse | null>(null);
  readonly preferences = signal<PreferencesRequest | null>(null);
  readonly loaded = signal(false);

  readonly hasPreferences = computed(() => {
    const prefs = this.preferences();
    return prefs !== null && Object.keys(prefs.workloads ?? {}).length > 0;
  });

  async getOptions(forceRefresh = false): Promise<PreferenceOptionsResponse> {
    const cached = this.options();
    if (cached && !forceRefresh) {
      return cached;
    }
    const result = await firstValueFrom(
      this.http.get<PreferenceOptionsResponse>(`${this.apiBaseUrl}/api/preferences/options`)
    );
    this.options.set(result);
    return result;
  }

  async loadPreferences(): Promise<PreferencesRequest | null> {
    await this.sessionService.ensureSession();
    if (!this.sessionService.sessionId()) {
      return null;
    }
    const result = await firstValueFrom(
      this.http.get<PreferencesRequest | null>(`${this.apiBaseUrl}/api/preferences`)
    );
    this.preferences.set(result);
    this.loaded.set(true);
    return result;
  }

  async savePreferences(payload: PreferencesRequest): Promise<PreferencesRequest> {
    await this.sessionService.ensureSession();
    const saved = await firstValueFrom(
      this.http.put<PreferencesRequest>(`${this.apiBaseUrl}/api/preferences`, payload)
    );
    this.preferences.set(saved);
    this.loaded.set(true);
    return saved;
  }

  clearLocalState(): void {
    this.preferences.set(null);
    this.loaded.set(false);
  }
}
