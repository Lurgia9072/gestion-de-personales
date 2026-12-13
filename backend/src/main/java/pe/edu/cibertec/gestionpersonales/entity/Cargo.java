package pe.edu.cibertec.gestionpersonales.entity;

import jakarta.persistence.*;
import lombok.*;

import java.math.BigDecimal;

/**
 * Cargo o puesto de trabajo con su rango salarial.
 */
@Entity
@Table(name = "cargo")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class Cargo {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "id_cargo")
    private Long id;

    @Column(nullable = false, unique = true, length = 80)
    private String nombre;

    @Column(length = 80)
    private String area;

    @Column(length = 250)
    private String descripcion;

    @Column(name = "salario_minimo", nullable = false, precision = 10, scale = 2)
    private BigDecimal salarioMinimo;

    @Column(name = "salario_maximo", nullable = false, precision = 10, scale = 2)
    private BigDecimal salarioMaximo;
}
