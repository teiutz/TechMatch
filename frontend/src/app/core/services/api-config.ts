import { InjectionToken } from '@angular/core';

export const API_BASE_URL = new InjectionToken<string>('API_BASE_URL', {
  providedIn: 'root',
  factory: () => 'http://localhost:8000',
});

export const SESSION_STORAGE_KEY = 'techmatch_session_id';
export const COMPARE_STORAGE_KEY = 'techmatch_compare_ids';
