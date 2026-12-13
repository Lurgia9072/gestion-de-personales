package pe.edu.cibertec.gestionpersonales.dto;

public record LoginResponse(
        String token,
        String tipo,
        long expiraEnMs,
        String correo,
        String nombre,
        String rol
) {
}
