package pe.edu.cibertec.gestionpersonales.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import pe.edu.cibertec.gestionpersonales.entity.Cargo;

import java.util.List;

public interface CargoRepository extends JpaRepository<Cargo, Long> {

    boolean existsByNombreIgnoreCase(String nombre);

    boolean existsByNombreIgnoreCaseAndIdNot(String nombre, Long id);

    List<Cargo> findAllByOrderByNombreAsc();
}
