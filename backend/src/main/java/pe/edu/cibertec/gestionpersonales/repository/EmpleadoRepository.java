package pe.edu.cibertec.gestionpersonales.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import pe.edu.cibertec.gestionpersonales.entity.Empleado;

import java.math.BigDecimal;
import java.util.List;
import java.util.Optional;

public interface EmpleadoRepository extends JpaRepository<Empleado, Long> {

    Optional<Empleado> findByNumeroDocumento(String numeroDocumento);

    List<Empleado> findByNumeroDocumentoContainingOrderByApellidosAsc(String numeroDocumento);

    boolean existsByNumeroDocumento(String numeroDocumento);

    boolean existsByNumeroDocumentoAndIdNot(String numeroDocumento, Long id);

    List<Empleado> findAllByOrderByIdDesc();

    long countByCargoId(Long idCargo);

    @Query("select coalesce(sum(e.salario), 0) from Empleado e where e.estado = 'ACTIVO'")
    BigDecimal sumarPlanillaActiva();

    @Query("select e.cargo.id, count(e), coalesce(avg(e.salario), 0) from Empleado e group by e.cargo.id")
    List<Object[]> resumenPorCargo();

    long countByEstado(@Param("estado") String estado);
}
