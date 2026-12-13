import { Component, EventEmitter, Input, Output } from '@angular/core';

@Component({
  selector: 'app-error-banner',
  standalone: true,
  template: `
    <div class="tm-alert tm-alert-error" role="alert">
      <div>
        <strong>{{ title }}</strong>
        <div>{{ message }}</div>
      </div>
      @if (showRetry) {
        <button type="button" class="tm-btn tm-btn-sm tm-btn-secondary" (click)="retry.emit()">
          Retry
        </button>
      }
    </div>
  `,
})
export class ErrorBannerComponent {
  @Input() title = 'Something went wrong';
  @Input({ required: true }) message!: string;
  @Input() showRetry = true;
  @Output() retry = new EventEmitter<void>();
}
