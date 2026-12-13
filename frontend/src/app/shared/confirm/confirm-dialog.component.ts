import { Component, HostListener, inject } from '@angular/core';
import { ConfirmService } from '../../core/services/confirm.service';
import { IconComponent } from '../icon/icon.component';

@Component({
  selector: 'app-confirm-dialog',
  standalone: true,
  imports: [IconComponent],
  template: `
  @if (confirm.state(); as s) {
    <div class="backdrop" (click)="confirm.close(false)">
      <div class="dialog" (click)="$event.stopPropagation()" role="alertdialog">
        <div class="ic" [class.danger]="s.danger"><app-icon [name]="s.danger ? 'trash' : 'alert'" [size]="22" [stroke]="2"/></div>
        <h3>{{ s.title }}</h3>
        <p>{{ s.message }}</p>
        <div class="actions">
          <button class="btn btn-ghost" (click)="confirm.close(false)">Cancelar</button>
          <button class="btn" [class.btn-danger]="s.danger" [class.btn-primary]="!s.danger" (click)="confirm.close(true)">
            {{ s.confirmText ?? 'Confirmar' }}
          </button>
        </div>
      </div>
    </div>
  }`,
  styles: [`
    .backdrop { position: fixed; inset: 0; z-index: 900; background: rgba(15,23,42,.45); display: grid; place-items: center; animation: fade .2s both; padding: 20px; }
    .dialog { width: 400px; max-width: 100%; background: #fff; border-radius: 16px; padding: 26px; text-align: center; animation: pop .3s cubic-bezier(.34,1.56,.64,1) both; }
    .ic { width: 52px; height: 52px; margin: 0 auto 14px; border-radius: 50%; display: grid; place-items: center; background: #fef3c7; color: #d97706; }
    .ic.danger { background: #fee2e2; color: #dc2626; animation: wobble .6s .2s both; }
    h3 { margin: 0 0 6px; font-size: 18px; }
    p { margin: 0 0 22px; color: var(--muted); font-size: 14px; line-height: 1.5; }
    .actions { display: flex; gap: 10px; justify-content: center; }
    .actions .btn { min-width: 120px; justify-content: center; }
    @keyframes fade { from { opacity: 0; } }
    @keyframes pop { from { opacity: 0; transform: scale(.9) translateY(10px); } }
    @keyframes wobble { 0%,100% { transform: rotate(0); } 25% { transform: rotate(-12deg); } 50% { transform: rotate(10deg); } 75% { transform: rotate(-6deg); } }
  `]
})
export class ConfirmDialogComponent {
  confirm = inject(ConfirmService);
  @HostListener('document:keydown.escape') onEsc() { this.confirm.close(false); }
}
