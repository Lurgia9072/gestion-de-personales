import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { CurrencyPipe } from '@angular/common';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { CargoService } from '../../core/services/cargo.service';
import { ToastService } from '../../core/services/toast.service';
import { ConfirmService } from '../../core/services/confirm.service';
import { handleHttpError } from '../../core/services/error.util';
import { Cargo } from '../../core/models';
import { IconComponent } from '../../shared/icon/icon.component';

/** Consulta de cargos y salarios (con mantenimiento basico). */
@Component({
  selector: 'app-cargos',
  standalone: true,
  imports: [CurrencyPipe, ReactiveFormsModule, IconComponent],
  templateUrl: './cargos.component.html',
  styleUrl: './cargos.component.scss'
})
export class CargosComponent implements OnInit {
  private service = inject(CargoService);
  private toast = inject(ToastService);
  private confirm = inject(ConfirmService);
  private fb = inject(FormBuilder);

  cargos = signal<Cargo[]>([]);
  filtro = signal('');
  leavingId = signal<number | null>(null);
  formOpen = signal(false);
  editing = signal<Cargo | null>(null);

  maxSalario = computed(() => Math.max(1, ...this.cargos().map(c => c.salarioMaximo)));
  filtrados = computed(() => {
    const f = this.filtro().toLowerCase().trim();
    return f ? this.cargos().filter(c => (c.nombre + ' ' + (c.area ?? '')).toLowerCase().includes(f)) : this.cargos();
  });

  form = this.fb.nonNullable.group({
    nombre: ['', [Validators.required, Validators.maxLength(80)]],
    area: ['', [Validators.maxLength(80)]],
    descripcion: ['', [Validators.maxLength(250)]],
    salarioMinimo: [0, [Validators.required, Validators.min(0.01)]],
    salarioMaximo: [0, [Validators.required, Validators.min(0.01)]]
  });

  ngOnInit() { this.cargar(); }

  cargar() {
    this.service.listar().subscribe({
      next: c => this.cargos.set(c),
      error: err => handleHttpError(err, this.toast, 'cargar los cargos')
    });
  }

  left(v: number) { return (v / this.maxSalario()) * 100; }

  nuevo() {
    this.editing.set(null);
    this.form.reset({ nombre: '', area: '', descripcion: '', salarioMinimo: 0, salarioMaximo: 0 });
    this.formOpen.set(true);
  }

  editar(c: Cargo) {
    this.editing.set(c);
    this.form.reset({ nombre: c.nombre, area: c.area ?? '', descripcion: c.descripcion ?? '',
      salarioMinimo: c.salarioMinimo, salarioMaximo: c.salarioMaximo });
    this.formOpen.set(true);
  }

  guardar() {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      this.toast.warning('Complete el nombre del cargo y un rango salarial válido.', 'Formulario incompleto');
      return;
    }
    const v = this.form.getRawValue();
    if (Number(v.salarioMinimo) > Number(v.salarioMaximo)) {
      this.toast.warning('El salario mínimo no puede ser mayor que el salario máximo.', 'Rango inválido');
      return;
    }
    const e = this.editing();
    const req = e ? this.service.actualizar(e.id!, v) : this.service.registrar(v);
    req.subscribe({
      next: res => {
        this.toast.success(`El cargo "${res.nombre}" se ${e ? 'actualizó' : 'registró'} correctamente.`, e ? 'Cargo actualizado' : 'Cargo registrado');
        this.formOpen.set(false);
        this.cargar();
      },
      error: err => handleHttpError(err, this.toast, e ? 'actualizar el cargo' : 'registrar el cargo')
    });
  }

  async eliminar(c: Cargo) {
    if ((c.totalEmpleados ?? 0) > 0) {
      this.toast.warning(`El cargo "${c.nombre}" tiene ${c.totalEmpleados} empleado(s) asignado(s). Reasígnelos antes de eliminarlo.`, 'No se puede eliminar');
      return;
    }
    const ok = await this.confirm.ask({ title: '¿Eliminar cargo?', message: `Se eliminará el cargo "${c.nombre}".`, confirmText: 'Sí, eliminar', danger: true });
    if (!ok) return;
    this.service.eliminar(c.id!).subscribe({
      next: () => {
        this.leavingId.set(c.id!);
        setTimeout(() => { this.cargos.update(l => l.filter(x => x.id !== c.id)); this.leavingId.set(null); }, 450);
        this.toast.success(`El cargo "${c.nombre}" fue eliminado.`, 'Cargo eliminado');
      },
      error: err => handleHttpError(err, this.toast, 'eliminar el cargo')
    });
  }

  invalid(name: keyof typeof this.form.controls) {
    const c = this.form.controls[name];
    return c.invalid && (c.touched || c.dirty);
  }
}
