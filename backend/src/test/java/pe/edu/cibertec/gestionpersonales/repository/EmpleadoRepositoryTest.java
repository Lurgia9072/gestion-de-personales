package pe.edu.cibertec.gestionpersonales.repository;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest;
import pe.edu.cibertec.gestionpersonales.entity.Cargo;
import pe.edu.cibertec.gestionpersonales.entity.Empleado;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Pruebas de la capa de acceso a datos (Spring Data JPA) para Empleado:
 * insertar, actualizar, eliminar y listar.
 */
@DataJpaTest
class EmpleadoRepositoryTest {

    @Autowired
    private EmpleadoRepository empleadoRepository;
    @Autowired
    private CargoRepository cargoRepository;

    private Cargo cargo;

    @BeforeEach
    void setUp() {
        cargo = cargoRepository.save(Cargo.builder().nombre("Desarrollador Web").area("Tecnologia")
                .salarioMinimo(new BigDecimal("3000")).salarioMaximo(new BigDecimal("5500")).build());
    }

    private Empleado nuevo(String documento, String nombres) {
        return Empleado.builder().tipoDocumento("DNI").numeroDocumento(documento)
                .nombres(nombres).apellidos("Perez Lopez").correo("test@empresa.pe")
                .fechaIngreso(LocalDate.of(2024, 1, 15)).salario(new BigDecimal("4000"))
                .cargo(cargo).build();
    }

    @Test
    @DisplayName("Insertar: guarda un empleado y genera su id")
    void insertarEmpleado() {
        Empleado guardado = empleadoRepository.save(nuevo("70000001", "Juan"));

        assertThat(guardado.getId()).isNotNull();
        assertThat(guardado.getEstado()).isEqualTo("ACTIVO");
        assertThat(guardado.getFechaRegistro()).isNotNull();
        assertThat(empleadoRepository.existsByNumeroDocumento("70000001")).isTrue();
    }

    @Test
    @DisplayName("Actualizar: modifica los datos personales de un empleado")
    void actualizarEmpleado() {
        Empleado guardado = empleadoRepository.save(nuevo("70000002", "Maria"));

        guardado.setNombres("Maria Fernanda");
        guardado.setTelefono("987654321");
        guardado.setSalario(new BigDecimal("4500"));
        empleadoRepository.saveAndFlush(guardado);

        Empleado actualizado = empleadoRepository.findById(guardado.getId()).orElseThrow();
        assertThat(actualizado.getNombres()).isEqualTo("Maria Fernanda");
        assertThat(actualizado.getTelefono()).isEqualTo("987654321");
        assertThat(actualizado.getSalario()).isEqualByComparingTo("4500");
    }

    @Test
    @DisplayName("Eliminar: borra un empleado de la base de datos")
    void eliminarEmpleado() {
        Empleado guardado = empleadoRepository.save(nuevo("70000003", "Pedro"));
        Long id = guardado.getId();

        empleadoRepository.deleteById(id);

        assertThat(empleadoRepository.findById(id)).isEmpty();
        assertThat(empleadoRepository.existsByNumeroDocumento("70000003")).isFalse();
    }

    @Test
    @DisplayName("Listar: devuelve todos los empleados registrados")
    void listarEmpleados() {
        empleadoRepository.save(nuevo("70000004", "Luis"));
        empleadoRepository.save(nuevo("70000005", "Rosa"));
        empleadoRepository.save(nuevo("70000006", "Ana"));

        List<Empleado> lista = empleadoRepository.findAllByOrderByIdDesc();

        assertThat(lista).hasSize(3);
        assertThat(lista.get(0).getNombres()).isEqualTo("Ana");
    }

    @Test
    @DisplayName("Buscar por documento: encuentra al empleado exacto")
    void buscarPorDocumento() {
        empleadoRepository.save(nuevo("70000007", "Carlos"));

        Optional<Empleado> encontrado = empleadoRepository.findByNumeroDocumento("70000007");
        Optional<Empleado> noExiste = empleadoRepository.findByNumeroDocumento("99999999");

        assertThat(encontrado).isPresent();
        assertThat(encontrado.get().getNombres()).isEqualTo("Carlos");
        assertThat(noExiste).isEmpty();
        assertThat(empleadoRepository.findByNumeroDocumentoContainingOrderByApellidosAsc("0000007")).hasSize(1);
    }

    @Test
    @DisplayName("Consultas agregadas: cuenta por cargo y suma la planilla activa")
    void consultasAgregadas() {
        empleadoRepository.save(nuevo("70000008", "A"));
        Empleado inactivo = nuevo("70000009", "B");
        inactivo.setEstado("INACTIVO");
        empleadoRepository.save(inactivo);

        assertThat(empleadoRepository.countByCargoId(cargo.getId())).isEqualTo(2);
        assertThat(empleadoRepository.countByEstado("ACTIVO")).isEqualTo(1);
        assertThat(empleadoRepository.sumarPlanillaActiva()).isEqualByComparingTo("4000");
    }
}
