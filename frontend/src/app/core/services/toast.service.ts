import { Injectable, signal } from '@angular/core';

export type ToastType = 'success' | 'error' | 'warning' | 'info';

export interface Toast {
  id: number;
  type: ToastType;
  title: string;
  message: string;
  duration: number;
  leaving?: boolean;
}

/** Servicio centralizado de mensajes (exito, error, advertencia, informacion). */
@Injectable({ providedIn: 'root' })
export class ToastService {
  readonly toasts = signal<Toast[]>([]);
  private seq = 0;

  success(message: string, title = 'Operación exitosa') { this.show('success', title, message); }
  error(message: string, title = 'No se logró completar') { this.show('error', title, message, 6000); }
  warning(message: string, title = 'Atención') { this.show('warning', title, message, 5000); }
  info(message: string, title = 'Información') { this.show('info', title, message); }

  show(type: ToastType, title: string, message: string, duration = 4000) {
    const toast: Toast = { id: ++this.seq, type, title, message, duration };
    this.toasts.update(list => [...list.slice(-3), toast]);
    setTimeout(() => this.dismiss(toast.id), duration);
  }

  dismiss(id: number) {
    this.toasts.update(list => list.map(t => (t.id === id ? { ...t, leaving: true } : t)));
    setTimeout(() => this.toasts.update(list => list.filter(t => t.id !== id)), 280);
  }
}
