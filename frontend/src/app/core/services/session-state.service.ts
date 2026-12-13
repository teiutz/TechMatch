import { isPlatformBrowser } from '@angular/common';
import { Injectable, PLATFORM_ID, inject, signal } from '@angular/core';
import { SESSION_STORAGE_KEY } from './api-config';

@Injectable({ providedIn: 'root' })
export class SessionStateService {
  private readonly platformId = inject(PLATFORM_ID);
  private readonly _sessionId = signal<string | null>(this.readStoredSessionId());

  readonly sessionId = this._sessionId.asReadonly();

  private readStoredSessionId(): string | null {
    if (!isPlatformBrowser(this.platformId)) {
      return null;
    }
    return localStorage.getItem(SESSION_STORAGE_KEY);
  }

  setSessionId(sessionId: string): void {
    this._sessionId.set(sessionId);
    if (isPlatformBrowser(this.platformId)) {
      localStorage.setItem(SESSION_STORAGE_KEY, sessionId);
    }
  }

  clearSessionId(): void {
    this._sessionId.set(null);
    if (isPlatformBrowser(this.platformId)) {
      localStorage.removeItem(SESSION_STORAGE_KEY);
    }
  }
}
