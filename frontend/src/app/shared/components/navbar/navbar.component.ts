import { Component, computed, inject, signal } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';
import { CompareService } from '../../../core/services/compare.service';
import { InteractionService } from '../../../core/services/interaction.service';
import { PreferencesService } from '../../../core/services/preferences.service';

@Component({
  selector: 'app-navbar',
  standalone: true,
  imports: [RouterLink, RouterLinkActive],
  templateUrl: './navbar.component.html',
  styleUrl: './navbar.component.css',
})
export class NavbarComponent {
  private readonly compareService = inject(CompareService);
  private readonly interactionService = inject(InteractionService);
  private readonly preferencesService = inject(PreferencesService);

  readonly mobileMenuOpen = signal(false);

  readonly compareCount = this.compareService.count;
  readonly likedCount = this.interactionService.likedCount;
  readonly hasPreferences = computed(() => this.preferencesService.hasPreferences());

  toggleMobileMenu(): void {
    this.mobileMenuOpen.update((open) => !open);
  }

  closeMobileMenu(): void {
    this.mobileMenuOpen.set(false);
  }
}
