package pe.edu.cibertec.gestionpersonales.service.impl;

import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.edu.cibertec.gestionpersonales.dto.EmpleadoDTO;
import pe.edu.cibertec.gestionpersonales.dto.ResumenDTO;
import pe.edu.cibertec.gestionpersonales.entity.Cargo;
import pe.edu.cibertec.gestionpersonales.entity.Empleado;
import pe.edu.cibertec.gestionpersonales.exception.RecursoNoEncontradoException;
import pe.edu.cibertec.gestionpersonales.exception.ReglaNegocioException;
import pe.edu.cibertec.gestionpersonales.repository.CargoRepository;
import pe.edu.cibertec.gestionpersonales.repository.EmpleadoRepository;
import pe.edu.cibertec.gestionpersonales.service.EmpleadoService;

import java.util.List;

@Service
@RequiredArgsConstructor
public class EmpleadoServiceImpl implements EmpleadoService {

    private final EmpleadoRepository empleadoRepository;
    private final CargoRepository cargoRepository;

    @Override
    @Transactional(readOnly = true)
    public List<EmpleadoDTO> listar() {
        return empleadoRepository.findAllByOrderByIdDesc().stream().map(EmpleadoServiceImpl::toDto).toList();
    }

    @Override
    @Transactional(readOnly = true)
    public EmpleadoDTO obtener(Long id) {
        return toDto(buscar(id));
    }

    @Override
    @Transactional(readOnly = true)
    public EmpleadoDTO buscarPorDocumento(String numeroDocumento) {
        return empleadoRepository.findByNumeroDocumento(numeroDocumento.trim())
                .map(EmpleadoServiceImpl::toDto)
                .orElseThrow(() -> new RecursoNoEncontradoException(
                        "No se encontró ningún empleado con documento " + numeroDocumento));
    }

    @Override
    @Transactional(readOnly = true)
    public List<EmpleadoDTO> buscarPorDocumentoParcial(String texto) {
        return empleadoRepository.findByNumeroDocumentoContainingOrderByApellidosAsc(texto.trim())
                .stream().map(EmpleadoServiceImpl::toDto).toList();
    }

    @Override
    @Transactional
    public EmpleadoDTO registrar(EmpleadoDTO dto) {
        if (empleadoRepository.existsByNumeroDocumento(dto.getNumeroDocumento().trim())) {
            throw new ReglaNegocioException("Ya existe un empleado registrado con el documento "
                    + dto.getNumeroDocumento());
        }
        Empleado empleado = new Empleado();
        copiar(dto, empleado);
        return toDto(empleadoRepository.save(empleado));
    }

    @Override
    @Transactional
    public EmpleadoDTO actualizar(Long id, EmpleadoDTO dto) {
        Empleado empleado = buscar(id);
        if (empleadoRepository.existsByNumeroDocumentoAndIdNot(dto.getNumeroDocumento().trim(), id)) {
            throw new ReglaNegocioException("El documento " + dto.getNumeroDocumento()
                    + " ya pertenece a otro empleado");
        }
        copiar(dto, empleado);
        return toDto(empleadoRepository.saveAndFlush(empleado));
    }

    @Override
    @Transactional
    public void eliminar(Long id) {
        empleadoRepository.delete(buscar(id));
    }

    @Override
    @Transactional(readOnly = true)
    public ResumenDTO resumen() {
        return new ResumenDTO(empleadoRepository.count(), empleadoRepository.countByEstado("ACTIVO"),
                cargoRepository.count(), empleadoRepository.sumarPlanillaActiva());
    }

    private Empleado buscar(Long id) {
        return empleadoRepository.findById(id)
                .orElseThrow(() -> new RecursoNoEncontradoException("No existe el empleado con id " + id));
    }

    private void copiar(EmpleadoDTO dto, Empleado e) {
        Cargo cargo = cargoRepository.findById(dto.getIdCargo())
                .orElseThrow(() -> new RecursoNoEncontradoException("No existe el cargo con id " + dto.getIdCargo()));

        // Regla de negocio: el salario debe estar dentro del rango del cargo
        if (dto.getSalario().compareTo(cargo.getSalarioMinimo()) < 0
                || dto.getSalario().compareTo(cargo.getSalarioMaximo()) > 0) {
            throw new ReglaNegocioException(String.format(
                    "El salario debe estar entre S/ %,.2f y S/ %,.2f para el cargo %s",
                    cargo.getSalarioMinimo(), cargo.getSalarioMaximo(), cargo.getNombre()));
        }

        e.setTipoDocumento(dto.getTipoDocumento());
        e.setNumeroDocumento(dto.getNumeroDocumento().trim());
        e.setNombres(dto.getNombres().trim());
        e.setApellidos(dto.getApellidos().trim());
        e.setCorreo(vacioANull(dto.getCorreo()));
        e.setTelefono(vacioANull(dto.getTelefono()));
        e.setDireccion(vacioANull(dto.getDireccion()));
        e.setFechaNacimiento(dto.getFechaNacimiento());
        e.setFechaIngreso(dto.getFechaIngreso());
        e.setSalario(dto.getSalario());
        e.setEstado(dto.getEstado() == null || dto.getEstado().isBlank() ? "ACTIVO" : dto.getEstado());
        e.setCargo(cargo);
    }

    private static String vacioANull(String s) {
        return s == null || s.isBlank() ? null : s.trim();
    }

    static EmpleadoDTO toDto(Empleado e) {
        return EmpleadoDTO.builder()
                .id(e.getId()).tipoDocumento(e.getTipoDocumento()).numeroDocumento(e.getNumeroDocumento())
                .nombres(e.getNombres()).apellidos(e.getApellidos()).correo(e.getCorreo())
                .telefono(e.getTelefono()).direccion(e.getDireccion())
                .fechaNacimiento(e.getFechaNacimiento()).fechaIngreso(e.getFechaIngreso())
                .salario(e.getSalario()).estado(e.getEstado())
                .idCargo(e.getCargo().getId()).nombreCargo(e.getCargo().getNombre())
                .fechaRegistro(e.getFechaRegistro()).fechaActualizacion(e.getFechaActualizacion())
                .build();
    }
}
