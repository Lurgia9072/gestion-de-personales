package pe.edu.cibertec.gestionpersonales.exception;

/** Error de regla de negocio (datos duplicados, salario fuera de rango, etc.). */
public class ReglaNegocioException extends RuntimeException {
    public ReglaNegocioException(String mensaje) {
        super(mensaje);
    }
}
