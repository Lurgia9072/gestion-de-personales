import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { forkJoin } from 'rxjs';
import { EmpleadoService } from '../../core/services/empleado.service';
import { CargoService } from '../../core/services/cargo.service';
import { ToastService } from '../../core/services/toast.service';
import { AuthService } from '../../core/services/auth.service';
import { handleHttpError } from '../../core/services/error.util';
import { Cargo, Empleado, Resumen } from '../../core/models';
import { IconComponent } from '../../shared/icon/icon.component';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [RouterLink, IconComponent],
  template: `
  <div class="page-head fade-up">
    <div>
      <h1>Hola, {{ firstName() }} 👋</h1>
      <p>Resumen general del personal de la organización.</p>
    </div>
    <a class="btn btn-primary" routerLink="/empleados"><app-icon name="plus" [size]="17"/> Gestionar empleados</a>
  </div>

  <div class="kpis">
    @for (k of kpis(); track k.label; let i = $index) {
      <div class="card kpi fade-up" [style.animation-delay.ms]="80 * i">
        <div class="ic" [style.background]="k.bg" [style.color]="k.color"><app-icon [name]="k.icon" [size]="20"/></div>
        <span>{{ k.label }}</span>
        <strong>{{ k.value }}</strong>
      </div>
    }
  </div>

  <div class="cols">
    <div class="card fade-up" style="animation-delay: .3s">
      <div class="card-head"><h3>Últimos empleados registrados</h3><a routerLink="/empleados">Ver todos</a></div>
      <ul class="recent">
        @for (e of recientes(); track e.id) {
          <li>
            <div class="av">{{ e.nombres[0] }}{{ e.apellidos[0] }}</div>
            <div class="who"><strong>{{ e.nombres }} {{ e.apellidos }}</strong><span>{{ e.nombreCargo }}</span></div>
            <span class="mono">{{ e.numeroDocumento }}</span>
          </li>
        } @empty { <li class="empty">Aún no hay empleados registrados.</li> }
      </ul>
    </div>
    <div class="card fade-up" style="animation-delay: .4s">
      <div class="card-head"><h3>Empleados por cargo</h3><a routerLink="/cargos">Ver cargos</a></div>
      <div class="bars">
        @for (c of cargos(); track c.id) {
          <div class="bar-row">
            <div class="bar-label"><span>{{ c.nombre }}</span><b>{{ c.totalEmpleados }}</b></div>
            <div class="bar"><span [style.width.%]="pct(c.totalEmpleados ?? 0)"></span></div>
          </div>
        }
      </div>
    </div>
  </div>`,
  styles: [`
    .kpis { display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 16px; margin-bottom: 20px; }
    .kpi { padding: 20px; display: flex; flex-direction: column; gap: 6px; transition: transform .2s, box-shadow .2s; }
    .kpi:hover { transform: translateY(-3px); box-shadow: 0 14px 28px -14px rgba(15,23,42,.25); }
    .kpi .ic { width: 40px; height: 40px; border-radius: 11px; display: grid; place-items: center; margin-bottom: 8px; }
    .kpi span { color: var(--muted); font-size: 13px; }
    .kpi strong { font-size: 26px; letter-spacing: -.02em; }
    .cols { display: grid; grid-template-columns: 1.2fr 1fr; gap: 16px; }
    .card-head { display: flex; justify-content: space-between; align-items: center; padding: 18px 20px; border-bottom: 1px solid var(--border); }
    .card-head h3 { margin: 0; font-size: 15px; }
    .card-head a { color: var(--primary); text-decoration: none; font-weight: 600; font-size: 13px; }
    .recent { list-style: none; margin: 0; padding: 6px 0; }
    .recent li { display: flex; align-items: center; gap: 12px; padding: 10px 20px; }
    .av { width: 36px; height: 36px; border-radius: 50%; display: grid; place-items: center; background: var(--primary-50); color: var(--primary); font-weight: 700; font-size: 12.5px; }
    .who { flex: 1; display: flex; flex-direction: column; }
    .who span { color: var(--muted); font-size: 12.5px; }
    .bars { padding: 16px 20px; display: grid; gap: 14px; }
    .bar-label { display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 6px; color: #334155; }
    .bar { height: 8px; border-radius: 99px; background: #f1f5f9; overflow: hidden; }
    .bar span { display: block; height: 100%; border-radius: 99px; background: linear-gradient(90deg,#4f46e5,#0ea5e9); animation: fill 1s .5s ease both; transform-origin: left; }
    @keyframes fill { from { transform: scaleX(0); } }
    @media (max-width: 1100px) { .kpis { grid-template-columns: repeat(2, 1fr); } .cols { grid-template-columns: 1fr; } }
  `]
})
export class DashboardComponent implements OnInit {
  private empleadoService = inject(EmpleadoService);
  private cargoService = inject(CargoService);
  private toast = inject(ToastService);
  private auth = inject(AuthService);

  resumen = signal<Resumen | null>(null);
  empleados = signal<Empleado[]>([]);
  cargos = signal<Cargo[]>([]);
  recientes = computed(() => this.empleados().slice(0, 5));
  firstName = computed(() => (this.auth.session()?.nombre ?? '').split(' ')[0]);
  private max = computed(() => Math.max(1, ...this.cargos().map(c => c.totalEmpleados ?? 0)));

  kpis = computed(() => {
    const r = this.resumen();
    const money = new Intl.NumberFormat('es-PE', { style: 'currency', currency: 'PEN', maximumFractionDigits: 0 });
    return [
      { label: 'Total de empleados', value: r?.totalEmpleados ?? '—', icon: 'users', bg: '#eef2ff', color: '#4f46e5' },
      { label: 'Empleados activos', value: r?.empleadosActivos ?? '—', icon: 'userCheck', bg: '#dcfce7', color: '#16a34a' },
      { label: 'Cargos registrados', value: r?.totalCargos ?? '—', icon: 'briefcase', bg: '#e0f2fe', color: '#0284c7' },
      { label: 'Planilla mensual', value: r ? money.format(r.planillaMensual) : '—', icon: 'wallet', bg: '#fef3c7', color: '#d97706' }
    ];
  });

  ngOnInit() {
    forkJoin({ r: this.empleadoService.resumen(), e: this.empleadoService.listar(), c: this.cargoService.listar() })
      .subscribe({
        next: ({ r, e, c }) => { this.resumen.set(r); this.empleados.set(e); this.cargos.set(c); },
        error: err => handleHttpError(err, this.toast, 'cargar el resumen')
      });
  }

  pct(n: number) { return (n / this.max()) * 100; }
}
