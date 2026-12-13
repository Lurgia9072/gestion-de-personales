import { Component, input } from '@angular/core';

/**
 * Logo animado de "Gestión de Personales".
 * - animated=true: dibuja el trazo, aparece el relleno y queda flotando (login / carga).
 * - Siempre: al pasar el mouse las figuras se balancean.
 */
@Component({
  selector: 'app-logo',
  standalone: true,
  template: `
  <div class="logo" [class.animated]="animated()" [class.pulse]="pulse()" [style.--s.px]="size()">
    <svg viewBox="0 0 64 64" [attr.width]="size()" [attr.height]="size()" aria-label="Gestión de Personales">
      <defs>
        <linearGradient id="gp-grad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#4f46e5"/>
          <stop offset="100%" stop-color="#0ea5e9"/>
        </linearGradient>
      </defs>
      <rect class="bg" x="2" y="2" width="60" height="60" rx="16" fill="url(#gp-grad)"/>
      <g class="people" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">
        <circle class="p p1" cx="25" cy="24" r="7"/>
        <path class="p p2" d="M12 47c0-7.5 5.8-12 13-12s13 4.5 13 12"/>
        <circle class="p p3" cx="42" cy="27" r="5" opacity=".85"/>
        <path class="p p4" d="M41 37c5.8 0 10.5 3.6 10.5 9.5" opacity=".85"/>
      </g>
      <circle class="dot" cx="50" cy="14" r="3.2" fill="#a7f3d0"/>
    </svg>
    @if (showText()) {
      <div class="txt">
        <strong>Gestión de Personales</strong>
        @if (subtitle()) { <span>{{ subtitle() }}</span> }
      </div>
    }
  </div>`,
  styles: [`
    :host { display: inline-flex; }
    .logo { display: inline-flex; align-items: center; gap: 12px; }
    .txt { display: flex; flex-direction: column; line-height: 1.15; }
    .txt strong { font-size: 15px; font-weight: 700; color: var(--text); letter-spacing: -.01em; }
    .txt span { font-size: 12px; color: var(--muted); }
    svg { flex-shrink: 0; overflow: visible; filter: drop-shadow(0 6px 14px rgba(79,70,229,.28)); }
    .people { transform-origin: 32px 40px; transition: transform .4s cubic-bezier(.34,1.56,.64,1); }
    .logo:hover .people { transform: rotate(-6deg) scale(1.05); }
    .dot { transform-origin: 50px 14px; animation: blink 2.6s ease-in-out infinite; }

    .animated .bg { animation: pop .6s cubic-bezier(.34,1.56,.64,1) both; transform-origin: center; }
    .animated .p { stroke-dasharray: 80; stroke-dashoffset: 80; animation: draw 1s ease forwards; }
    .animated .p2 { animation-delay: .25s; }
    .animated .p3 { animation-delay: .45s; }
    .animated .p4 { animation-delay: .6s; }
    .animated svg { animation: float 4s ease-in-out 1.2s infinite; }
    .pulse svg { animation: beat 1.1s ease-in-out infinite; }

    @keyframes draw { to { stroke-dashoffset: 0; } }
    @keyframes pop { from { transform: scale(.4) rotate(-20deg); opacity: 0; } to { transform: scale(1) rotate(0); opacity: 1; } }
    @keyframes float { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
    @keyframes beat { 0%,100% { transform: scale(1); } 50% { transform: scale(1.08); } }
    @keyframes blink { 0%,100% { transform: scale(1); opacity: 1; } 50% { transform: scale(1.35); opacity: .6; } }
  `]
})
export class LogoComponent {
  size = input<number>(40);
  animated = input<boolean>(false);
  pulse = input<boolean>(false);
  showText = input<boolean>(false);
  subtitle = input<string>('');
}
