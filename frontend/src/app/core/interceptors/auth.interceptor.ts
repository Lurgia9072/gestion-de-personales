import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { catchError, finalize, throwError } from 'rxjs';
import { AuthService } from '../services/auth.service';
import { LoadingService } from '../services/loading.service';
import { ToastService } from '../services/toast.service';

/** Agrega el JWT a cada peticion, controla el indicador de carga y la sesion expirada. */
export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const auth = inject(AuthService);
  const loading = inject(LoadingService);
  const toast = inject(ToastService);

  const token = auth.token;
  const request = token && !req.url.endsWith('/auth/login')
    ? req.clone({ setHeaders: { Authorization: `Bearer ${token}` } })
    : req;

  const msg = req.method === 'GET' ? 'Cargando información...'
    : req.method === 'DELETE' ? 'Eliminando registro...'
    : req.url.endsWith('/auth/login') ? 'Validando credenciales...'
    : 'Guardando cambios...';
  loading.start(msg);

  return next(request).pipe(
    catchError((err: HttpErrorResponse) => {
      if (err.status === 401 && !req.url.endsWith('/auth/login')) {
        toast.warning('Su sesión expiró. Inicie sesión nuevamente.', 'Sesión finalizada');
        auth.logout();
      }
      return throwError(() => err);
    }),
    finalize(() => loading.stop())
  );
};
