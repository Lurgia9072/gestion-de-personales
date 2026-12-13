import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { environment } from '../../../environments/environment';
import { Cargo } from '../models';

/** Consume la API REST de cargos y salarios. */
@Injectable({ providedIn: 'root' })
export class CargoService {
  private http = inject(HttpClient);
  private url = `${environment.apiUrl}/cargos`;

  listar() { return this.http.get<Cargo[]>(this.url); }
  obtener(id: number) { return this.http.get<Cargo>(`${this.url}/${id}`); }
  registrar(c: Cargo) { return this.http.post<Cargo>(this.url, c); }
  actualizar(id: number, c: Cargo) { return this.http.put<Cargo>(`${this.url}/${id}`, c); }
  eliminar(id: number) { return this.http.delete<{ mensaje: string }>(`${this.url}/${id}`); }
}
