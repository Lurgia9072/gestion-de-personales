export interface LoginRequest { correo: string; password: string; }

export interface LoginResponse {
  token: string; tipo: string; expiraEnMs: number;
  correo: string; nombre: string; rol: string;
}

export interface Cargo {
  id?: number;
  nombre: string;
  area?: string;
  descripcion?: string;
  salarioMinimo: number;
  salarioMaximo: number;
  totalEmpleados?: number;
  salarioPromedio?: number;
}

export interface Empleado {
  id?: number;
  tipoDocumento: 'DNI' | 'CE' | 'PASAPORTE';
  numeroDocumento: string;
  nombres: string;
  apellidos: string;
  correo?: string | null;
  telefono?: string | null;
  direccion?: string | null;
  fechaNacimiento?: string | null;
  fechaIngreso: string;
  salario: number;
  estado: 'ACTIVO' | 'INACTIVO';
  idCargo: number;
  nombreCargo?: string;
  fechaRegistro?: string;
  fechaActualizacion?: string;
}

export interface Resumen {
  totalEmpleados: number;
  empleadosActivos: number;
  totalCargos: number;
  planillaMensual: number;
}

export interface ApiError {
  estado: number;
  error: string;
  mensaje: string;
  detalles?: Record<string, string>;
}
