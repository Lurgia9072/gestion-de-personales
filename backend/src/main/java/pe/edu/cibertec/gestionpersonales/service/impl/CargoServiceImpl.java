package pe.edu.cibertec.gestionpersonales.service.impl;

import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.edu.cibertec.gestionpersonales.dto.CargoDTO;
import pe.edu.cibertec.gestionpersonales.entity.Cargo;
import pe.edu.cibertec.gestionpersonales.exception.RecursoNoEncontradoException;
import pe.edu.cibertec.gestionpersonales.exception.ReglaNegocioException;
import pe.edu.cibertec.gestionpersonales.repository.CargoRepository;
import pe.edu.cibertec.gestionpersonales.repository.EmpleadoRepository;
import pe.edu.cibertec.gestionpersonales.service.CargoService;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class CargoServiceImpl implements CargoService {

    private final CargoRepository cargoRepository;
    private final EmpleadoRepository empleadoRepository;

    @Override
    @Transactional(readOnly = true)
    public List<CargoDTO> listar() {
        Map<Long, Object[]> resumen = new HashMap<>();
        empleadoRepository.resumenPorCargo().forEach(r -> resumen.put((Long) r[0], r));
        return cargoRepository.findAllByOrderByNombreAsc().stream().map(c -> {
            CargoDTO dto = toDto(c);
            Object[] r = resumen.get(c.getId());
            dto.setTotalEmpleados(r == null ? 0L : (Long) r[1]);
            dto.setSalarioPromedio(r == null ? BigDecimal.ZERO
                    : new BigDecimal(r[2].toString()).setScale(2, RoundingMode.HALF_UP));
            return dto;
        }).toList();
    }

    @Override
    @Transactional(readOnly = true)
    public CargoDTO obtener(Long id) {
        CargoDTO dto = toDto(buscar(id));
        dto.setTotalEmpleados(empleadoRepository.countByCargoId(id));
        return dto;
    }

    @Override
    @Transactional
    public CargoDTO registrar(CargoDTO dto) {
        validarRango(dto);
        if (cargoRepository.existsByNombreIgnoreCase(dto.getNombre().trim())) {
            throw new ReglaNegocioException("Ya existe un cargo con el nombre '" + dto.getNombre() + "'");
        }
        Cargo cargo = new Cargo();
        copiar(dto, cargo);
        return toDto(cargoRepository.save(cargo));
    }

    @Override
    @Transactional
    public CargoDTO actualizar(Long id, CargoDTO dto) {
        Cargo cargo = buscar(id);
        validarRango(dto);
        if (cargoRepository.existsByNombreIgnoreCaseAndIdNot(dto.getNombre().trim(), id)) {
            throw new ReglaNegocioException("Ya existe otro cargo con el nombre '" + dto.getNombre() + "'");
        }
        copiar(dto, cargo);
        return toDto(cargoRepository.save(cargo));
    }

    @Override
    @Transactional
    public void eliminar(Long id) {
        Cargo cargo = buscar(id);
        long asignados = empleadoRepository.countByCargoId(id);
        if (asignados > 0) {
            throw new ReglaNegocioException("No se puede eliminar el cargo: tiene " + asignados
                    + " empleado(s) asignado(s)");
        }
        cargoRepository.delete(cargo);
    }

    private Cargo buscar(Long id) {
        return cargoRepository.findById(id)
                .orElseThrow(() -> new RecursoNoEncontradoException("No existe el cargo con id " + id));
    }

    private void validarRango(CargoDTO dto) {
        if (dto.getSalarioMinimo().compareTo(dto.getSalarioMaximo()) > 0) {
            throw new ReglaNegocioException("El salario mínimo no puede ser mayor al salario máximo");
        }
    }

    private void copiar(CargoDTO dto, Cargo cargo) {
        cargo.setNombre(dto.getNombre().trim());
        cargo.setArea(dto.getArea());
        cargo.setDescripcion(dto.getDescripcion());
        cargo.setSalarioMinimo(dto.getSalarioMinimo());
        cargo.setSalarioMaximo(dto.getSalarioMaximo());
    }

    static CargoDTO toDto(Cargo c) {
        return CargoDTO.builder().id(c.getId()).nombre(c.getNombre()).area(c.getArea())
                .descripcion(c.getDescripcion()).salarioMinimo(c.getSalarioMinimo())
                .salarioMaximo(c.getSalarioMaximo()).build();
    }
}
