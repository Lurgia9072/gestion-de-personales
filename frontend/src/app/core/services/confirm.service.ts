import { Injectable, signal } from '@angular/core';

export interface ConfirmOptions {
  title: string;
  message: string;
  confirmText?: string;
  danger?: boolean;
}

/** Dialogo de confirmacion reutilizable (por ejemplo, antes de eliminar). */
@Injectable({ providedIn: 'root' })
export class ConfirmService {
  readonly state = signal<(ConfirmOptions & { resolve: (ok: boolean) => void }) | null>(null);

  ask(options: ConfirmOptions): Promise<boolean> {
    return new Promise(resolve => this.state.set({ ...options, resolve }));
  }

  close(ok: boolean) {
    const s = this.state();
    if (s) { s.resolve(ok); this.state.set(null); }
  }
}
