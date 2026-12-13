import { HttpClient } from '@angular/common/http';
import { Injectable, computed, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { Observable, tap } from 'rxjs';
import { environment } from '../../../environments/environment';
import { LoginRequest, LoginResponse } from '../models';

const KEY = 'gp_session';

/** Consume el servicio REST de login y guarda la sesion (JWT) en el navegador. */
@Injectable({ providedIn: 'root' })
export class AuthService {
  private http = inject(HttpClient);
  private router = inject(Router);

  readonly session = signal<LoginResponse | null>(this.restore());
  readonly isLoggedIn = computed(() => this.session() !== null);

  login(req: LoginRequest): Observable<LoginResponse> {
    return this.http.post<LoginResponse>(`${environment.apiUrl}/auth/login`, req).pipe(
      tap(res => {
        const expira = Date.now() + res.expiraEnMs;
        localStorage.setItem(KEY, JSON.stringify({ ...res, expira }));
        this.session.set(res);
      })
    );
  }

  logout() {
    localStorage.removeItem(KEY);
    this.session.set(null);
    this.router.navigate(['/login']);
  }

  get token(): string | null {
    return this.session()?.token ?? null;
  }

  private restore(): LoginResponse | null {
    try {
      const raw = localStorage.getItem(KEY);
      if (!raw) return null;
      const data = JSON.parse(raw);
      if (!data.expira || data.expira < Date.now()) {
        localStorage.removeItem(KEY);
        return null;
      }
      return data;
    } catch {
      return null;
    }
  }
}
