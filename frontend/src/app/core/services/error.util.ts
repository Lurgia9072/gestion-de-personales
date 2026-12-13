import { HttpErrorResponse } from '@angular/common/http';
import { ToastService } from './toast.service';

/**
 * Muestra el mensaje adecuado segun el tipo de error devuelto por la API:
 *  - 400 / 409  -> advertencia (datos invalidos o regla de negocio)
 *  - 404        -> advertencia (no encontrado)
 *  - 0 / 5xx    -> error (no se logro la operacion)
 */
export function handleHttpError(err: unknown, toast: ToastService, accion: string) {
  if (!(err instanceof HttpErrorResponse)) {
    toast.error(`No se logró ${accion}.`);
    return;
  }
  const mensaje: string | undefined = err.error?.mensaje;
  switch (true) {
    case err.status === 0:
      toast.error('No hay conexión con el servidor. Verifique que la API esté en ejecución.', `No se logró ${accion}`);
      break;
    case err.status === 401:
      break; // lo maneja el interceptor
    case err.status === 400:
      toast.warning(mensaje ?? 'Revise los datos ingresados.', 'Datos inválidos');
      break;
    case err.status === 404:
      toast.warning(mensaje ?? 'El registro no existe.', 'No encontrado');
      break;
    case err.status === 409:
      toast.warning(mensaje ?? 'La operación no cumple las reglas del negocio.', 'No permitido');
      break;
    default:
      toast.error(mensaje ?? 'Ocurrió un error inesperado en el servidor.', `No se logró ${accion}`);
  }
}
