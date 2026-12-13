import { Component, OnInit, computed, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import { InteractionService } from '../../core/services/interaction.service';
import { PreferencesService } from '../../core/services/preferences.service';
import { SessionService } from '../../core/services/session.service';

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [RouterLink],
  templateUrl: './home.component.html',
  styleUrl: './home.component.css',
})
export class HomeComponent implements OnInit {
  private readonly sessionService = inject(SessionService);
  private readonly preferencesService = inject(PreferencesService);
  private readonly interactionService = inject(InteractionService);

  readonly hasPreferences = computed(() => this.preferencesService.hasPreferences());
  readonly likedCount = this.interactionService.likedCount;
  readonly sessionId = this.sessionService.sessionId;
  readonly sessionError = this.sessionService.error;

  async ngOnInit(): Promise<void> {
    await this.sessionService.ensureSession();
    if (this.sessionService.sessionId() && !this.preferencesService.loaded()) {
      await Promise.allSettled([
        this.preferencesService.loadPreferences(),
        this.interactionService.loadInteractions(),
      ]);
    }
  }
}
