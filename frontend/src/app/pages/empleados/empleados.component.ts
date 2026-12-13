import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { CurrencyPipe, DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpErrorResponse } from '@angular/common/http';
import { Observable } from 'rxjs';
import { EmpleadoService } from '../../core/services/empleado.service';
import { CargoService } from '../../core/services/cargo.service';
import { ToastService } from '../../core/services/toast.service';
import { ConfirmService } from '../../core/services/confirm.service';
import { handleHttpError } from '../../core/services/error.util';
import { Cargo, Empleado } from '../../core/models';
import { IconComponent } from '../../shared/icon/icon.component';
import { EmpleadoFormComponent } from './empleado-form.component';

@Component({
  selector: 'app-empleados',
  standalone: true,
  imports: [CurrencyPipe, DatePipe, FormsModule, IconComponent, EmpleadoFormComponent],
  templateUrl: './empleados.component.html',
  styleUrl: './empleados.component.scss'
})
export class EmpleadosComponent implements OnInit {
  private service = inject(EmpleadoService);
  private cargoService = inject(CargoService);
  private toast = inject(ToastService);
  private confirm = inject(ConfirmService);

  empleados = signal<Empleado[]>([]);
  cargos = signal<Cargo[]>([]);
  documento = '';
  filtroActivo = signal<string | null>(null);
  leavingId = signal<number | null>(null);
  newId = signal<number | null>(null);

  formOpen = signal(false);
  editing = signal<Empleado | null>(null);

  total = computed(() => this.empleados().length);

  ngOnInit() {
    this.cargoService.listar().subscribe({
      next: c => this.cargos.set(c),
      error: err => handleHttpError(err, this.toast, 'cargar los cargos')
    });
    this.cargar();
  }

  cargar() {
    this.service.listar().subscribe({
      next: data => { this.empleados.set(data); this.filtroActivo.set(null); },
      error: err => handleHttpError(err, this.toast, 'cargar los empleados')
    });
  }

  /** Busqueda por documento: exacta (GET /documento/{n}) o parcial (GET ?documento=). */
  buscar() {
    const doc = this.documento.trim();
    if (!doc) {
      this.toast.warning('Ingrese un número de documento para realizar la búsqueda.', 'Campo vacío');
      return;
    }
    if (!/^[A-Za-z0-9]+$/.test(doc)) {
      this.toast.warning('El documento solo puede contener letras y números.', 'Formato inválido');
      return;
    }
    const exacta = doc.length >= 8;
    const req: Observable<Empleado | Empleado[]> = exacta ? this.service.buscarPorDocumento(doc) : this.service.listar(doc);
    req.subscribe({
      next: res => {
        const lista = Array.isArray(res) ? res : [res];
        this.empleados.set(lista);
        this.filtroActivo.set(doc);
        if (lista.length === 0) {
          this.toast.warning(`No se encontraron empleados cuyo documento contenga "${doc}".`, 'Sin resultados');
        } else {
          this.toast.info(`Se encontró ${lista.length} empleado(s) con el documento "${doc}".`, 'Búsqueda completada');
        }
      },
      error: (err: HttpErrorResponse) => {
        if (err.status === 404) {
          this.empleados.set([]);
          this.filtroActivo.set(doc);
        }
        handleHttpError(err, this.toast, 'realizar la búsqueda');
      }
    });
  }

  limpiar() {
    this.documento = '';
    this.cargar();
  }

  nuevo() {
    if (this.cargos().length === 0) {
      this.toast.warning('Primero debe registrar al menos un cargo.', 'Sin cargos');
      return;
    }
    this.editing.set(null);
    this.formOpen.set(true);
  }

  editar(e: Empleado) {
    this.editing.set(e);
    this.formOpen.set(true);
  }

  onSaved(e: Empleado) {
    const existe = this.empleados().some(x => x.id === e.id);
    this.empleados.update(list => existe ? list.map(x => x.id === e.id ? e : x) : [e, ...list]);
    this.formOpen.set(false);
    this.newId.set(e.id!);
    setTimeout(() => this.newId.set(null), 2000);
  }

  async eliminar(e: Empleado) {
    const ok = await this.confirm.ask({
      title: '¿Eliminar empleado?',
      message: `Se eliminará a ${e.nombres} ${e.apellidos} (${e.tipoDocumento} ${e.numeroDocumento}). Esta acción no se puede deshacer.`,
      confirmText: 'Sí, eliminar',
      danger: true
    });
    if (!ok) {
      this.toast.info('La eliminación fue cancelada.', 'Operación cancelada');
      return;
    }
    this.service.eliminar(e.id!).subscribe({
      next: () => {
        this.leavingId.set(e.id!);
        setTimeout(() => {
          this.empleados.update(list => list.filter(x => x.id !== e.id));
          this.leavingId.set(null);
        }, 450);
        this.toast.success(`${e.nombres} ${e.apellidos} fue eliminado correctamente.`, 'Empleado eliminado');
      },
      error: err => handleHttpError(err, this.toast, 'eliminar el empleado')
    });
  }

  initials(e: Empleado) {
    return (e.nombres[0] + e.apellidos[0]).toUpperCase();
  }
}
