import { Injectable, computed, signal } from '@angular/core';

/** Contador de peticiones HTTP en curso para mostrar el indicador de carga. */
@Injectable({ providedIn: 'root' })
export class LoadingService {
  private pending = signal(0);
  readonly message = signal('Cargando...');
  readonly active = computed(() => this.pending() > 0);

  start(message = 'Cargando...') {
    this.message.set(message);
    this.pending.update(n => n + 1);
  }

  stop() {
    this.pending.update(n => Math.max(0, n - 1));
  }
}
