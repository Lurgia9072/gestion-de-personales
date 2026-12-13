package pe.edu.cibertec.gestionpersonales.repository;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest;
import pe.edu.cibertec.gestionpersonales.entity.Cargo;

import java.math.BigDecimal;
import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Pruebas de la capa de acceso a datos para Cargo: insertar, actualizar, eliminar y listar.
 */
@DataJpaTest
class CargoRepositoryTest {

    @Autowired
    private CargoRepository cargoRepository;

    private Cargo cargo(String nombre, int min, int max) {
        return Cargo.builder().nombre(nombre).area("Area").descripcion("Descripcion")
                .salarioMinimo(BigDecimal.valueOf(min)).salarioMaximo(BigDecimal.valueOf(max)).build();
    }

    @Test
    @DisplayName("Insertar cargo")
    void insertar() {
        Cargo guardado = cargoRepository.save(cargo("Contador", 3200, 5000));
        assertThat(guardado.getId()).isNotNull();
        assertThat(cargoRepository.existsByNombreIgnoreCase("contador")).isTrue();
    }

    @Test
    @DisplayName("Actualizar salario de un cargo")
    void actualizar() {
        Cargo guardado = cargoRepository.save(cargo("Analista", 3800, 6000));
        guardado.setSalarioMaximo(new BigDecimal("6500"));
        cargoRepository.saveAndFlush(guardado);

        assertThat(cargoRepository.findById(guardado.getId()).orElseThrow().getSalarioMaximo())
                .isEqualByComparingTo("6500");
        assertThat(cargoRepository.existsByNombreIgnoreCaseAndIdNot("Analista", guardado.getId())).isFalse();
    }

    @Test
    @DisplayName("Eliminar cargo")
    void eliminar() {
        Cargo guardado = cargoRepository.save(cargo("Temporal", 1200, 1500));
        cargoRepository.delete(guardado);
        assertThat(cargoRepository.findById(guardado.getId())).isEmpty();
    }

    @Test
    @DisplayName("Listar cargos ordenados por nombre")
    void listar() {
        cargoRepository.save(cargo("Zeta", 1, 2));
        cargoRepository.save(cargo("Alfa", 1, 2));
        List<Cargo> lista = cargoRepository.findAllByOrderByNombreAsc();
        assertThat(lista).extracting(Cargo::getNombre).containsExactly("Alfa", "Zeta");
    }
}
