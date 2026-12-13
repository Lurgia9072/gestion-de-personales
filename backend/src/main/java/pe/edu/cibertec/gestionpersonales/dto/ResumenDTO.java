package pe.edu.cibertec.gestionpersonales.dto;

import java.math.BigDecimal;

public record ResumenDTO(
        long totalEmpleados,
        long empleadosActivos,
        long totalCargos,
        BigDecimal planillaMensual
) {
}
