package pe.edu.cibertec.gestionpersonales.service;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import pe.edu.cibertec.gestionpersonales.dto.EmpleadoDTO;
import pe.edu.cibertec.gestionpersonales.entity.Cargo;
import pe.edu.cibertec.gestionpersonales.entity.Empleado;
import pe.edu.cibertec.gestionpersonales.exception.RecursoNoEncontradoException;
import pe.edu.cibertec.gestionpersonales.exception.ReglaNegocioException;
import pe.edu.cibertec.gestionpersonales.repository.CargoRepository;
import pe.edu.cibertec.gestionpersonales.repository.EmpleadoRepository;
import pe.edu.cibertec.gestionpersonales.service.impl.EmpleadoServiceImpl;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

/** Pruebas unitarias de las reglas de negocio del servicio de empleados. */
@ExtendWith(MockitoExtension.class)
class EmpleadoServiceImplTest {

    @Mock
    private EmpleadoRepository empleadoRepository;
    @Mock
    private CargoRepository cargoRepository;
    @InjectMocks
    private EmpleadoServiceImpl service;

    private Cargo cargo;
    private EmpleadoDTO dto;

    @BeforeEach
    void setUp() {
        cargo = Cargo.builder().id(1L).nombre("Desarrollador Web")
                .salarioMinimo(new BigDecimal("3000")).salarioMaximo(new BigDecimal("5500")).build();
        dto = EmpleadoDTO.builder().tipoDocumento("DNI").numeroDocumento("70000001")
                .nombres("Juan").apellidos("Perez").fechaIngreso(LocalDate.now())
                .salario(new BigDecimal("4000")).idCargo(1L).build();
    }

    @Test
    @DisplayName("Registrar empleado valido")
    void registrarOk() {
        when(empleadoRepository.existsByNumeroDocumento("70000001")).thenReturn(false);
        when(cargoRepository.findById(1L)).thenReturn(Optional.of(cargo));
        when(empleadoRepository.save(any(Empleado.class))).thenAnswer(inv -> {
            Empleado e = inv.getArgument(0);
            e.setId(10L);
            return e;
        });

        EmpleadoDTO res = service.registrar(dto);

        assertThat(res.getId()).isEqualTo(10L);
        assertThat(res.getNombreCargo()).isEqualTo("Desarrollador Web");
        assertThat(res.getEstado()).isEqualTo("ACTIVO");
    }

    @Test
    @DisplayName("No permite documento duplicado")
    void documentoDuplicado() {
        when(empleadoRepository.existsByNumeroDocumento("70000001")).thenReturn(true);
        assertThatThrownBy(() -> service.registrar(dto)).isInstanceOf(ReglaNegocioException.class)
                .hasMessageContaining("Ya existe");
        verify(empleadoRepository, never()).save(any());
    }

    @Test
    @DisplayName("No permite salario fuera del rango del cargo")
    void salarioFueraDeRango() {
        dto.setSalario(new BigDecimal("9000"));
        when(empleadoRepository.existsByNumeroDocumento("70000001")).thenReturn(false);
        when(cargoRepository.findById(1L)).thenReturn(Optional.of(cargo));
        assertThatThrownBy(() -> service.registrar(dto)).isInstanceOf(ReglaNegocioException.class)
                .hasMessageContaining("El salario debe estar entre");
    }

    @Test
    @DisplayName("Buscar por documento inexistente lanza 404")
    void documentoNoExiste() {
        when(empleadoRepository.findByNumeroDocumento("11111111")).thenReturn(Optional.empty());
        assertThatThrownBy(() -> service.buscarPorDocumento("11111111"))
                .isInstanceOf(RecursoNoEncontradoException.class);
    }
}
