package pe.edu.cibertec.gestionpersonales.dto;

import java.time.LocalDateTime;
import java.util.Map;

public record ApiError(
        LocalDateTime fecha,
        int estado,
        String error,
        String mensaje,
        Map<String, String> detalles
) {
    public static ApiError of(int estado, String error, String mensaje) {
        return new ApiError(LocalDateTime.now(), estado, error, mensaje, Map.of());
    }
}
