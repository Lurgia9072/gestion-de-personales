import { Component, HostListener, OnInit, computed, inject, input, output, signal } from '@angular/core';
import { CurrencyPipe } from '@angular/common';
import { AbstractControl, FormBuilder, ReactiveFormsModule, ValidationErrors, Validators } from '@angular/forms';
import { toSignal } from '@angular/core/rxjs-interop';
import { EmpleadoService } from '../../core/services/empleado.service';
import { ToastService } from '../../core/services/toast.service';
import { handleHttpError } from '../../core/services/error.util';
import { Cargo, Empleado } from '../../core/models';
import { IconComponent } from '../../shared/icon/icon.component';

function noFutura(c: AbstractControl): ValidationErrors | null {
  if (!c.value) return null;
  return new Date(c.value) > new Date() ? { futura: true } : null;
}

/** Formulario modal para registrar (POST) o editar (PUT) un empleado. */
@Component({
  selector: 'app-empleado-form',
  standalone: true,
  imports: [ReactiveFormsModule, CurrencyPipe, IconComponent],
  templateUrl: './empleado-form.component.html'
})
export class EmpleadoFormComponent implements OnInit {
  private fb = inject(FormBuilder);
  private service = inject(EmpleadoService);
  private toast = inject(ToastService);

  empleado = input<Empleado | null>(null);
  cargos = input.required<Cargo[]>();
  saved = output<Empleado>();
  closed = output<void>();

  sending = signal(false);
  today = new Date().toISOString().slice(0, 10);

  form = this.fb.nonNullable.group({
    tipoDocumento: ['DNI' as 'DNI' | 'CE' | 'PASAPORTE', Validators.required],
    numeroDocumento: ['', [Validators.required, Validators.pattern(/^[A-Za-z0-9]{8,12}$/)]],
    nombres: ['', [Validators.required, Validators.maxLength(80)]],
    apellidos: ['', [Validators.required, Validators.maxLength(80)]],
    correo: ['', [Validators.email, Validators.maxLength(120)]],
    telefono: ['', [Validators.pattern(/^9\d{8}$/)]],
    direccion: ['', [Validators.maxLength(200)]],
    fechaNacimiento: ['', [noFutura]],
    fechaIngreso: [this.today, [Validators.required, noFutura]],
    idCargo: [0, [Validators.required, Validators.min(1)]],
    salario: [0, [Validators.required, Validators.min(0.01)]],
    estado: ['ACTIVO' as 'ACTIVO' | 'INACTIVO']
  });

  private idCargo = toSignal(this.form.controls.idCargo.valueChanges, { initialValue: 0 });
  private salario = toSignal(this.form.controls.salario.valueChanges, { initialValue: 0 });
  cargoSel = computed(() => this.cargos().find(c => c.id === Number(this.idCargo())));
  fueraDeRango = computed(() => {
    const c = this.cargoSel();
    const s = Number(this.salario());
    return !!c && s > 0 && (s < c.salarioMinimo || s > c.salarioMaximo);
  });

  get isEdit() { return !!this.empleado(); }

  ngOnInit() {
    const e = this.empleado();
    if (e) {
      this.form.patchValue({
        ...e,
        correo: e.correo ?? '', telefono: e.telefono ?? '', direccion: e.direccion ?? '',
        fechaNacimiento: e.fechaNacimiento ?? ''
      });
    }
  }

  invalid(name: keyof typeof this.form.controls) {
    const c = this.form.controls[name];
    return c.invalid && (c.touched || c.dirty);
  }

  usarSalarioMinimo() {
    const c = this.cargoSel();
    if (c) this.form.controls.salario.setValue(c.salarioMinimo);
  }

  guardar() {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      this.toast.warning('Complete correctamente los campos marcados en rojo.', 'Formulario incompleto');
      return;
    }
    if (this.fueraDeRango()) {
      const c = this.cargoSel()!;
      this.toast.warning(`El salario debe estar entre S/ ${c.salarioMinimo} y S/ ${c.salarioMaximo} para el cargo ${c.nombre}.`, 'Salario fuera de rango');
      return;
    }
    const v = this.form.getRawValue();
    const payload: Empleado = {
      ...v,
      idCargo: Number(v.idCargo),
      salario: Number(v.salario),
      fechaNacimiento: v.fechaNacimiento || null
    };
    this.sending.set(true);
    const req = this.isEdit
      ? this.service.actualizar(this.empleado()!.id!, payload)
      : this.service.registrar(payload);
    req.subscribe({
      next: res => {
        this.sending.set(false);
        this.toast.success(
          this.isEdit ? `Los datos de ${res.nombres} ${res.apellidos} se actualizaron correctamente.`
                      : `${res.nombres} ${res.apellidos} fue registrado correctamente.`,
          this.isEdit ? 'Empleado actualizado' : 'Empleado registrado');
        this.saved.emit(res);
      },
      error: err => {
        this.sending.set(false);
        handleHttpError(err, this.toast, this.isEdit ? 'actualizar el empleado' : 'registrar el empleado');
      }
    });
  }

  @HostListener('document:keydown.escape') onEsc() { this.closed.emit(); }
}
