import { Component } from '@angular/core';

@Component({
  selector: 'app-skeleton-card',
  standalone: true,
  template: `
    <article class="tm-card tm-card-body skel-card" aria-hidden="true">
      <div class="skel-top">
        <div class="tm-skeleton skel-pill"></div>
        <div class="tm-skeleton skel-score"></div>
      </div>
      <div class="tm-skeleton skel-title"></div>
      <div class="tm-skeleton skel-title-short"></div>
      <div class="tm-skeleton skel-price"></div>
      <div class="skel-specs">
        <div class="tm-skeleton skel-line"></div>
        <div class="tm-skeleton skel-line"></div>
        <div class="tm-skeleton skel-line"></div>
      </div>
      <div class="skel-actions">
        <div class="tm-skeleton skel-btn"></div>
        <div class="tm-skeleton skel-btn"></div>
      </div>
    </article>
  `,
  styles: `
    .skel-card {
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
    }
    .skel-top,
    .skel-actions {
      display: flex;
      justify-content: space-between;
      gap: 0.5rem;
    }
    .skel-pill {
      width: 5.5rem;
      height: 1.4rem;
    }
    .skel-score {
      width: 4rem;
      height: 1.4rem;
    }
    .skel-title {
      width: 90%;
      height: 1.25rem;
    }
    .skel-title-short {
      width: 65%;
      height: 1.25rem;
    }
    .skel-price {
      width: 7rem;
      height: 1.6rem;
    }
    .skel-specs {
      display: flex;
      flex-direction: column;
      gap: 0.45rem;
      margin-top: 0.25rem;
    }
    .skel-line {
      width: 100%;
      height: 0.9rem;
    }
    .skel-btn {
      flex: 1;
      height: 2.1rem;
    }
  `,
})
export class SkeletonCardComponent {}
