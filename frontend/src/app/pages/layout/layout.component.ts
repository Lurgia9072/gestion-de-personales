import { Component, computed, inject, signal } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { AuthService } from '../../core/services/auth.service';
import { ConfirmService } from '../../core/services/confirm.service';
import { ToastService } from '../../core/services/toast.service';
import { LogoComponent } from '../../shared/logo/logo.component';
import { IconComponent } from '../../shared/icon/icon.component';

@Component({
  selector: 'app-layout',
  standalone: true,
  imports: [RouterOutlet, RouterLink, RouterLinkActive, LogoComponent, IconComponent],
  template: `
  <div class="shell" [class.open]="menuOpen()">
    <aside class="sidebar">
      <div class="brand"><app-logo [size]="38" [showText]="true" subtitle="Panel administrativo"/></div>
      <nav>
        <span class="section">Menú</span>
        @for (item of menu; track item.path) {
          <a [routerLink]="item.path" routerLinkActive="active" (click)="menuOpen.set(false)">
            <app-icon [name]="item.icon"/> {{ item.label }}
          </a>
        }
      </nav>
      <div class="user">
        <div class="avatar">{{ initials() }}</div>
        <div class="who">
          <strong>{{ auth.session()?.nombre }}</strong>
          <span>{{ auth.session()?.correo }}</span>
        </div>
        <button class="icon-btn danger" title="Cerrar sesión" (click)="logout()"><app-icon name="logout"/></button>
      </div>
    </aside>
    <div class="scrim" (click)="menuOpen.set(false)"></div>
    <main class="content">
      <header class="mobile-top">
        <button class="icon-btn" (click)="menuOpen.set(true)"><app-icon name="menu"/></button>
        <app-logo [size]="30" [showText]="true"/>
      </header>
      <router-outlet/>
    </main>
  </div>`,
  styles: [`
    .shell { display: grid; grid-template-columns: 260px 1fr; min-height: 100vh; }
    .sidebar { position: sticky; top: 0; height: 100vh; display: flex; flex-direction: column; background: #fff; border-right: 1px solid var(--border); padding: 20px 14px; }
    .brand { padding: 4px 8px 22px; border-bottom: 1px solid var(--border); }
    nav { display: flex; flex-direction: column; gap: 4px; padding: 18px 0; flex: 1; }
    .section { font-size: 11px; text-transform: uppercase; letter-spacing: .08em; color: #94a3b8; font-weight: 600; padding: 0 12px 8px; }
    nav a { position: relative; display: flex; align-items: center; gap: 12px; padding: 10px 12px; border-radius: 10px; color: #475569; text-decoration: none; font-weight: 500; transition: all .18s; }
    nav a:hover { background: var(--bg); color: var(--text); }
    nav a.active { background: var(--primary-50); color: var(--primary); font-weight: 600; }
    nav a.active::before { content: ''; position: absolute; left: -14px; top: 8px; bottom: 8px; width: 3px; border-radius: 0 3px 3px 0; background: var(--primary); animation: grow .3s ease; }
    .user { display: flex; align-items: center; gap: 10px; padding: 12px 8px 0; border-top: 1px solid var(--border); }
    .avatar { width: 38px; height: 38px; border-radius: 50%; display: grid; place-items: center; font-weight: 700; font-size: 13px; color: #fff; background: linear-gradient(135deg,#4f46e5,#0ea5e9); flex-shrink: 0; }
    .who { flex: 1; min-width: 0; display: flex; flex-direction: column; }
    .who strong { font-size: 13px; }
    .who span { font-size: 12px; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .content { padding: 32px 36px; min-width: 0; }
    .mobile-top, .scrim { display: none; }
    @keyframes grow { from { transform: scaleY(0); } }
    @media (max-width: 960px) {
      .shell { grid-template-columns: 1fr; }
      .sidebar { position: fixed; z-index: 700; left: 0; width: 260px; transform: translateX(-100%); transition: transform .25s ease; }
      .open .sidebar { transform: none; }
      .open .scrim { display: block; position: fixed; inset: 0; z-index: 650; background: rgba(15,23,42,.35); }
      .mobile-top { display: flex; align-items: center; gap: 10px; margin-bottom: 20px; }
      .content { padding: 20px 16px; }
    }
  `]
})
export class LayoutComponent {
  auth = inject(AuthService);
  private confirm = inject(ConfirmService);
  private toast = inject(ToastService);
  menuOpen = signal(false);

  menu = [
    { path: '/dashboard', label: 'Inicio', icon: 'dashboard' },
    { path: '/empleados', label: 'Empleados', icon: 'users' },
    { path: '/cargos', label: 'Cargos y salarios', icon: 'briefcase' }
  ];

  initials = computed(() => (this.auth.session()?.nombre ?? 'U')
    .split(' ').map(p => p[0]).slice(0, 2).join('').toUpperCase());

  async logout() {
    const ok = await this.confirm.ask({ title: '¿Cerrar sesión?', message: 'Tendrás que ingresar tus credenciales nuevamente para acceder.', confirmText: 'Cerrar sesión' });
    if (ok) {
      this.auth.logout();
      this.toast.info('Sesión cerrada correctamente.', 'Hasta pronto');
    }
  }
}
