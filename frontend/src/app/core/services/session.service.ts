import { isPlatformBrowser } from '@angular/common';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Injectable, PLATFORM_ID, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { SessionResponse } from '../models/api.models';
import { API_BASE_URL } from './api-config';
import { extractApiErrorMessage } from './error-utils';
import { SessionStateService } from './session-state.service';

@Injectable({ providedIn: 'root' })
export class SessionService {
  private readonly http = inject(HttpClient);
  private readonly apiBaseUrl = inject(API_BASE_URL);
  private readonly platformId = inject(PLATFORM_ID);
  private readonly sessionState = inject(SessionStateService);

  private ensurePromise: Promise<SessionResponse | null> | null = null;

  readonly sessionId = this.sessionState.sessionId;
  readonly session = signal<SessionResponse | null>(null);
  readonly initialized = signal(false);
  readonly loading = signal(false);
  readonly error = signal<string | null>(null);

  async ensureSession(): Promise<SessionResponse | null> {
    if (!isPlatformBrowser(this.platformId)) {
      return null;
    }

    if (this.initialized() && this.session() && this.sessionId()) {
      return this.session();
    }

    if (this.ensurePromise) {
      return this.ensurePromise;
    }

    this.ensurePromise = this.performEnsureSession();
    try {
      return await this.ensurePromise;
    } finally {
      this.ensurePromise = null;
    }
  }

  private async performEnsureSession(): Promise<SessionResponse | null> {
    this.loading.set(true);
    this.error.set(null);

    try {
      const existingId = this.sessionId();
      if (existingId) {
        try {
          const current = await firstValueFrom(
            this.http.get<SessionResponse>(`${this.apiBaseUrl}/api/sessions/current`)
          );
          this.session.set(current);
          this.initialized.set(true);
          return current;
        } catch (err) {
          if (err instanceof HttpErrorResponse && (err.status === 404 || err.status === 422)) {
            this.sessionState.clearSessionId();
          } else {
            throw err;
          }
        }
      }

      const created = await this.createSession();
      this.initialized.set(true);
      return created;
    } catch (err) {
      this.error.set(extractApiErrorMessage(err, 'Unable to initialize anonymous session.'));
      return null;
    } finally {
      this.loading.set(false);
    }
  }

  async createSession(): Promise<SessionResponse> {
    const created = await firstValueFrom(
      this.http.post<SessionResponse>(`${this.apiBaseUrl}/api/sessions`, {})
    );
    this.sessionState.setSessionId(created.session_id);
    this.session.set(created);
    this.error.set(null);
    return created;
  }

  async resetSession(): Promise<SessionResponse> {
    this.loading.set(true);
    this.error.set(null);

    try {
      if (this.sessionId()) {
        try {
          await firstValueFrom(
            this.http.delete(`${this.apiBaseUrl}/api/sessions/current`)
          );
        } catch (err) {
          if (!(err instanceof HttpErrorResponse && err.status === 404)) {
            throw err;
          }
        }
      }

      this.sessionState.clearSessionId();
      this.session.set(null);
      const created = await this.createSession();
      this.initialized.set(true);
      return created;
    } catch (err) {
      const message = extractApiErrorMessage(err, 'Failed to reset session.');
      this.error.set(message);
      throw err;
    } finally {
      this.loading.set(false);
    }
  }
}
