import { Component, inject } from '@angular/core';
import { ToastService } from '../../core/services/toast.service';
import { IconComponent } from '../icon/icon.component';

@Component({
  selector: 'app-toast-container',
  standalone: true,
  imports: [IconComponent],
  template: `
  <div class="stack" aria-live="polite">
    @for (t of toast.toasts(); track t.id) {
      <div class="toast {{ t.type }}" [class.leaving]="t.leaving" role="status">
        <div class="ic">
          <app-icon [name]="icons[t.type]" [size]="20" [stroke]="2"/>
        </div>
        <div class="body">
          <strong>{{ t.title }}</strong>
          <p>{{ t.message }}</p>
        </div>
        <button class="close" (click)="toast.dismiss(t.id)" aria-label="Cerrar">
          <app-icon name="x" [size]="16"/>
        </button>
        <span class="bar" [style.animation-duration.ms]="t.duration"></span>
      </div>
    }
  </div>`,
  styles: [`
    .stack { position: fixed; top: 20px; right: 20px; z-index: 1000; display: flex; flex-direction: column; gap: 10px; width: 360px; max-width: calc(100vw - 40px); }
    .toast { position: relative; overflow: hidden; display: flex; gap: 12px; align-items: flex-start; padding: 14px 14px 16px; background: #fff;
      border: 1px solid var(--border); border-radius: 12px; box-shadow: 0 12px 32px -8px rgba(15,23,42,.18);
      animation: in .38s cubic-bezier(.21,1.02,.73,1) both; }
    .toast.leaving { animation: out .28s ease forwards; }
    .ic { width: 34px; height: 34px; border-radius: 10px; display: grid; place-items: center; flex-shrink: 0; }
    .body { flex: 1; min-width: 0; }
    .body strong { display: block; font-size: 14px; color: var(--text); margin-bottom: 2px; }
    .body p { margin: 0; font-size: 13px; color: var(--muted); line-height: 1.45; }
    .close { border: 0; background: transparent; color: var(--muted); cursor: pointer; padding: 2px; border-radius: 6px; }
    .close:hover { background: var(--bg); color: var(--text); }
    .bar { position: absolute; left: 0; bottom: 0; height: 3px; width: 100%; transform-origin: left; animation: shrink linear forwards; }
    .success .ic { background: #dcfce7; color: #16a34a; } .success .bar { background: #22c55e; }
    .error   .ic { background: #fee2e2; color: #dc2626; } .error .bar { background: #ef4444; }
    .warning .ic { background: #fef3c7; color: #d97706; } .warning .bar { background: #f59e0b; }
    .info    .ic { background: #e0f2fe; color: #0284c7; } .info .bar { background: #0ea5e9; }
    .success .ic app-icon { animation: tick .5s .15s cubic-bezier(.34,1.56,.64,1) both; }
    .error .ic app-icon, .warning .ic app-icon { animation: shake .45s .15s both; }
    @keyframes in { from { opacity: 0; transform: translateX(40px) scale(.96); } to { opacity: 1; transform: none; } }
    @keyframes out { to { opacity: 0; transform: translateX(40px); height: 0; padding: 0; margin: -5px 0; } }
    @keyframes shrink { from { transform: scaleX(1); } to { transform: scaleX(0); } }
    @keyframes tick { from { transform: scale(0); } to { transform: scale(1); } }
    @keyframes shake { 0%,100% { transform: none; } 25% { transform: translateX(-3px); } 75% { transform: translateX(3px); } }
  `]
})
export class ToastContainerComponent {
  toast = inject(ToastService);
  icons: Record<string, string> = { success: 'checkCircle', error: 'xCircle', warning: 'alert', info: 'info' };
}
