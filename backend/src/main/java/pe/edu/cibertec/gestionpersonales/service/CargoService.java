package pe.edu.cibertec.gestionpersonales.service;

import pe.edu.cibertec.gestionpersonales.dto.CargoDTO;

import java.util.List;

public interface CargoService {
    List<CargoDTO> listar();
    CargoDTO obtener(Long id);
    CargoDTO registrar(CargoDTO dto);
    CargoDTO actualizar(Long id, CargoDTO dto);
    void eliminar(Long id);
}
