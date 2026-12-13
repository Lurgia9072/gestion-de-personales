import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { HttpErrorResponse } from '@angular/common/http';
import { Router } from '@angular/router';
import { AuthService } from '../../core/services/auth.service';
import { ToastService } from '../../core/services/toast.service';
import { LogoComponent } from '../../shared/logo/logo.component';
import { IconComponent } from '../../shared/icon/icon.component';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [ReactiveFormsModule, LogoComponent, IconComponent],
  templateUrl: './login.component.html',
  styleUrl: './login.component.scss'
})
export class LoginComponent {
  private fb = inject(FormBuilder);
  private auth = inject(AuthService);
  private toast = inject(ToastService);
  private router = inject(Router);

  showPass = signal(false);
  sending = signal(false);
  shake = signal(false);

  form = this.fb.nonNullable.group({
    correo: ['', [Validators.required, Validators.email]],
    password: ['', [Validators.required, Validators.minLength(3)]]
  });

  invalid(name: 'correo' | 'password') {
    const c = this.form.controls[name];
    return c.invalid && (c.touched || c.dirty);
  }

  submit() {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      this.triggerShake();
      this.toast.warning('Ingrese un correo válido y su contraseña para continuar.', 'Datos incompletos');
      return;
    }
    this.sending.set(true);
    this.auth.login(this.form.getRawValue()).subscribe({
      next: res => {
        this.toast.success(`Hola ${res.nombre}, ingresaste correctamente.`, '¡Bienvenido!');
        this.router.navigate(['/dashboard']);
      },
      error: (err: HttpErrorResponse) => {
        this.sending.set(false);
        this.triggerShake();
        if (err.status === 401) {
          this.toast.error('Correo o contraseña incorrectos. Verifique sus credenciales.', 'No se logró iniciar sesión');
        } else if (err.status === 400) {
          this.toast.warning(err.error?.mensaje ?? 'Revise los datos ingresados.', 'Datos inválidos');
        } else {
          this.toast.error('No hay conexión con el servidor. Intente nuevamente.', 'No se logró iniciar sesión');
        }
      }
    });
  }

  private triggerShake() {
    this.shake.set(false);
    setTimeout(() => this.shake.set(true));
  }
}
