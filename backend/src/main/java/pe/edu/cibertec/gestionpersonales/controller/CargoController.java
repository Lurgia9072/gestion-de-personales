package pe.edu.cibertec.gestionpersonales.controller;

import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import pe.edu.cibertec.gestionpersonales.dto.CargoDTO;
import pe.edu.cibertec.gestionpersonales.dto.MensajeResponse;
import pe.edu.cibertec.gestionpersonales.service.CargoService;

import java.util.List;

/**
 * API REST de cargos y salarios: GET, POST, PUT y DELETE.
 */
@RestController
@RequestMapping("/api/cargos")
@RequiredArgsConstructor
public class CargoController {

    private final CargoService cargoService;

    @GetMapping
    public List<CargoDTO> listar() {
        return cargoService.listar();
    }

    @GetMapping("/{id}")
    public CargoDTO obtener(@PathVariable Long id) {
        return cargoService.obtener(id);
    }

    @PostMapping
    public ResponseEntity<CargoDTO> registrar(@Valid @RequestBody CargoDTO dto) {
        return ResponseEntity.status(HttpStatus.CREATED).body(cargoService.registrar(dto));
    }

    @PutMapping("/{id}")
    public CargoDTO actualizar(@PathVariable Long id, @Valid @RequestBody CargoDTO dto) {
        return cargoService.actualizar(id, dto);
    }

    @DeleteMapping("/{id}")
    public MensajeResponse eliminar(@PathVariable Long id) {
        cargoService.eliminar(id);
        return new MensajeResponse("Cargo eliminado correctamente");
    }
}
