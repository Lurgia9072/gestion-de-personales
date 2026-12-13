import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { environment } from '../../../environments/environment';
import { Empleado, Resumen } from '../models';

/** Consume la API REST de empleados (GET, POST, PUT, DELETE). */
@Injectable({ providedIn: 'root' })
export class EmpleadoService {
  private http = inject(HttpClient);
  private url = `${environment.apiUrl}/empleados`;

  listar(documento?: string) {
    const params = documento ? new HttpParams().set('documento', documento) : undefined;
    return this.http.get<Empleado[]>(this.url, { params });
  }

  obtener(id: number) {
    return this.http.get<Empleado>(`${this.url}/${id}`);
  }

  buscarPorDocumento(numero: string) {
    return this.http.get<Empleado>(`${this.url}/documento/${encodeURIComponent(numero)}`);
  }

  resumen() {
    return this.http.get<Resumen>(`${this.url}/resumen`);
  }

  registrar(e: Empleado) {
    return this.http.post<Empleado>(this.url, e);
  }

  actualizar(id: number, e: Empleado) {
    return this.http.put<Empleado>(`${this.url}/${id}`, e);
  }

  eliminar(id: number) {
    return this.http.delete<{ mensaje: string }>(`${this.url}/${id}`);
  }
}
