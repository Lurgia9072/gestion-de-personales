package pe.edu.cibertec.gestionpersonales.dto;

import jakarta.validation.constraints.*;
import lombok.*;

import java.math.BigDecimal;

@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class CargoDTO {

    private Long id;

    @NotBlank(message = "El nombre del cargo es obligatorio")
    @Size(max = 80, message = "El nombre del cargo admite máximo 80 caracteres")
    private String nombre;

    @Size(max = 80, message = "El área admite máximo 80 caracteres")
    private String area;

    @Size(max = 250, message = "La descripción admite máximo 250 caracteres")
    private String descripcion;

    @NotNull(message = "El salario mínimo es obligatorio")
    @DecimalMin(value = "0.0", inclusive = false, message = "El salario mínimo debe ser mayor a 0")
    private BigDecimal salarioMinimo;

    @NotNull(message = "El salario máximo es obligatorio")
    @DecimalMin(value = "0.0", inclusive = false, message = "El salario máximo debe ser mayor a 0")
    private BigDecimal salarioMaximo;

    /** Solo lectura: cantidad de empleados con este cargo. */
    private Long totalEmpleados;

    /** Solo lectura: salario promedio pagado en este cargo. */
    private BigDecimal salarioPromedio;
}
