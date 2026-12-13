import { HttpErrorResponse } from '@angular/common/http';

interface FastApiValidationItem {
  loc?: Array<string | number>;
  msg?: string;
  type?: string;
}

export function extractApiErrorMessage(
  err: unknown,
  fallback = 'An unexpected error occurred. Please try again.'
): string {
  if (!(err instanceof HttpErrorResponse)) {
    return err instanceof Error ? err.message : fallback;
  }

  if (err.status === 0) {
    return 'Cannot connect to the TechMatch API server. Please ensure the backend is running.';
  }

  const detail = err.error?.detail;

  if (typeof detail === 'string' && detail.trim().length > 0) {
    return detail;
  }

  if (Array.isArray(detail) && detail.length > 0) {
    const messages = detail
      .map((item: FastApiValidationItem) => {
        const fieldPath = Array.isArray(item.loc)
          ? item.loc
              .filter((part) => part !== 'body' && part !== 'query')
              .join('.')
          : '';
        if (fieldPath && item.msg) {
          return `${fieldPath}: ${item.msg}`;
        }
        return item.msg ?? '';
      })
      .filter((msg) => msg.length > 0);

    if (messages.length > 0) {
      return messages.join(' | ');
    }
  }

  return err.message || fallback;
}

export function formatBrandLabel(value: string): string {
  if (!value) {
    return '';
  }
  const specialCases: Record<string, string> = {
    asus: 'ASUS',
    hp: 'HP',
    msi: 'MSI',
    lg: 'LG',
    amd: 'AMD',
    nvidia: 'NVIDIA',
    ibm: 'IBM',
  };
  const lower = value.toLowerCase();
  if (specialCases[lower]) {
    return specialCases[lower];
  }
  if (value !== lower) {
    return value;
  }
  return value.charAt(0).toUpperCase() + value.slice(1);
}

export function formatStorage(gb: number): string {
  if (gb >= 1000 && gb % 1000 === 0) {
    return `${gb / 1000} TB`;
  }
  if (gb >= 1024 && gb % 1024 === 0) {
    return `${gb / 1024} TB`;
  }
  return `${gb} GB`;
}

export function formatPriceRon(amount: number): string {
  return `${new Intl.NumberFormat('en-US', {
    maximumFractionDigits: 0,
  }).format(Math.round(amount))} RON`;
}
