package pe.edu.cibertec.gestionpersonales.service;

import pe.edu.cibertec.gestionpersonales.dto.EmpleadoDTO;
import pe.edu.cibertec.gestionpersonales.dto.ResumenDTO;

import java.util.List;

public interface EmpleadoService {
    List<EmpleadoDTO> listar();
    EmpleadoDTO obtener(Long id);
    EmpleadoDTO buscarPorDocumento(String numeroDocumento);
    List<EmpleadoDTO> buscarPorDocumentoParcial(String texto);
    EmpleadoDTO registrar(EmpleadoDTO dto);
    EmpleadoDTO actualizar(Long id, EmpleadoDTO dto);
    void eliminar(Long id);
    ResumenDTO resumen();
}
