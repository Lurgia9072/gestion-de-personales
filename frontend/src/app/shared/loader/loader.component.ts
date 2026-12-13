import { Component, inject } from '@angular/core';
import { LoadingService } from '../../core/services/loading.service';
import { LogoComponent } from '../logo/logo.component';

/** Indicador de carga global con el logo animado. */
@Component({
  selector: 'app-loader',
  standalone: true,
  imports: [LogoComponent],
  template: `
  @if (loading.active()) {
    <div class="topbar"><span></span></div>
    <div class="overlay">
      <div class="card">
        <div class="ring"><app-logo [size]="46" [pulse]="true"/></div>
        <p>{{ loading.message() }}</p>
      </div>
    </div>
  }`,
  styles: [`
    .topbar { position: fixed; top: 0; left: 0; right: 0; height: 3px; z-index: 1100; overflow: hidden; background: rgba(79,70,229,.12); }
    .topbar span { position: absolute; height: 100%; width: 40%; background: linear-gradient(90deg,#4f46e5,#0ea5e9); animation: slide 1s ease-in-out infinite; }
    .overlay { position: fixed; inset: 0; z-index: 1050; display: grid; place-items: center; background: rgba(248,250,252,.4);
      backdrop-filter: blur(1px); animation: fade .25s .15s both; }
    .card { display: flex; flex-direction: column; align-items: center; gap: 14px; padding: 26px 34px; background: #fff; border-radius: 16px;
      border: 1px solid var(--border); box-shadow: 0 20px 40px -12px rgba(15,23,42,.2); }
    .ring { position: relative; padding: 10px; }
    .ring::before { content: ''; position: absolute; inset: 0; border-radius: 50%; border: 3px solid #e0e7ff; border-top-color: #4f46e5; animation: spin .9s linear infinite; }
    p { margin: 0; font-size: 13px; color: var(--muted); font-weight: 500; }
    @keyframes slide { from { left: -40%; } to { left: 100%; } }
    @keyframes spin { to { transform: rotate(360deg); } }
    @keyframes fade { from { opacity: 0; } to { opacity: 1; } }
  `]
})
export class LoaderComponent {
  loading = inject(LoadingService);
}
