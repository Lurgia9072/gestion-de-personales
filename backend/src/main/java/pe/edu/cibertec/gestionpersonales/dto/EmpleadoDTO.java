package pe.edu.cibertec.gestionpersonales.dto;

import com.fasterxml.jackson.annotation.JsonFormat;
import jakarta.validation.constraints.*;
import lombok.*;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class EmpleadoDTO {

    private Long id;

    @NotBlank(message = "El tipo de documento es obligatorio")
    @Pattern(regexp = "DNI|CE|PASAPORTE", message = "Tipo de documento inválido (DNI, CE o PASAPORTE)")
    private String tipoDocumento;

    @NotBlank(message = "El numero de documento es obligatorio")
    @Pattern(regexp = "^[A-Za-z0-9]{8,12}$", message = "El documento debe tener entre 8 y 12 caracteres alfanuméricos")
    private String numeroDocumento;

    @NotBlank(message = "Los nombres son obligatorios")
    @Size(max = 80, message = "Los nombres admiten máximo 80 caracteres")
    private String nombres;

    @NotBlank(message = "Los apellidos son obligatorios")
    @Size(max = 80, message = "Los apellidos admiten máximo 80 caracteres")
    private String apellidos;

    @Email(message = "El correo no tiene un formato válido")
    @Size(max = 120)
    private String correo;

    @Pattern(regexp = "^$|^9\\d{8}$", message = "El teléfono debe tener 9 dígitos y empezar con 9")
    private String telefono;

    @Size(max = 200, message = "La dirección admite máximo 200 caracteres")
    private String direccion;

    @Past(message = "La fecha de nacimiento debe ser una fecha pasada")
    @JsonFormat(pattern = "yyyy-MM-dd")
    private LocalDate fechaNacimiento;

    @NotNull(message = "La fecha de ingreso es obligatoria")
    @PastOrPresent(message = "La fecha de ingreso no puede ser futura")
    @JsonFormat(pattern = "yyyy-MM-dd")
    private LocalDate fechaIngreso;

    @NotNull(message = "El salario es obligatorio")
    @DecimalMin(value = "0.0", inclusive = false, message = "El salario debe ser mayor a 0")
    private BigDecimal salario;

    @Pattern(regexp = "ACTIVO|INACTIVO", message = "Estado inválido (ACTIVO o INACTIVO)")
    private String estado;

    @NotNull(message = "El cargo es obligatorio")
    private Long idCargo;

    /** Solo lectura */
    private String nombreCargo;
    private LocalDateTime fechaRegistro;
    private LocalDateTime fechaActualizacion;
}
