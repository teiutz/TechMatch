import { Component, EventEmitter, Input, Output, computed, inject } from '@angular/core';
import { InteractionType } from '../../../core/models/api.models';
import { InteractionService } from '../../../core/services/interaction.service';

@Component({
  selector: 'app-feedback-buttons',
  standalone: true,
  template: `
    <div class="feedback-group">
      <button
        type="button"
        class="tm-btn tm-btn-sm tm-btn-secondary tm-btn-like"
        [class.active]="currentInteraction() === 'like'"
        [disabled]="isPending()"
        [attr.aria-pressed]="currentInteraction() === 'like'"
        title="Like this computer"
        (click)="onToggle('like')"
      >
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M7 10v12" />
          <path d="M15 5.88 14 10h5.83a2 2 0 0 1 1.92 2.56l-2.33 8A2 2 0 0 1 17.5 22H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2h2.76a2 2 0 0 0 1.79-1.11L12 2a3.13 3.13 0 0 1 3 3.88Z" />
        </svg>
        <span>{{ compact ? '' : 'Like' }}</span>
      </button>

      <button
        type="button"
        class="tm-btn tm-btn-sm tm-btn-secondary tm-btn-dislike"
        [class.active]="currentInteraction() === 'dislike'"
        [disabled]="isPending()"
        [attr.aria-pressed]="currentInteraction() === 'dislike'"
        title="Dislike this computer"
        (click)="onToggle('dislike')"
      >
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M17 14V2" />
          <path d="M9 18.12 10 14H4.17a2 2 0 0 1-1.92-2.56l2.33-8A2 2 0 0 1 6.5 2H20a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-2.76a2 2 0 0 0-1.79 1.11L12 22a3.13 3.13 0 0 1-3-3.88Z" />
        </svg>
        <span>{{ compact ? '' : 'Dislike' }}</span>
      </button>
    </div>
  `,
  styles: `
    .feedback-group {
      display: inline-flex;
      gap: 0.4rem;
    }
  `,
})
export class FeedbackButtonsComponent {
  private readonly interactionService = inject(InteractionService);

  @Input({ required: true }) productId!: number;
  @Input() compact = false;

  @Output() feedbackChanged = new EventEmitter<InteractionType | null>();
  @Output() feedbackError = new EventEmitter<unknown>();

  readonly currentInteraction = computed(() =>
    this.interactionService.getInteraction(this.productId)
  );

  readonly isPending = computed(() =>
    this.interactionService.isPending(this.productId)
  );

  async onToggle(type: InteractionType): Promise<void> {
    try {
      const updated = await this.interactionService.toggleInteraction(this.productId, type);
      this.feedbackChanged.emit(updated);
    } catch (err) {
      this.feedbackError.emit(err);
    }
  }
}
