package pe.edu.cibertec.gestionpersonales.controller;

import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import pe.edu.cibertec.gestionpersonales.dto.EmpleadoDTO;
import pe.edu.cibertec.gestionpersonales.dto.MensajeResponse;
import pe.edu.cibertec.gestionpersonales.dto.ResumenDTO;
import pe.edu.cibertec.gestionpersonales.service.EmpleadoService;

import java.util.List;

/**
 * API REST de empleados: GET, POST, PUT y DELETE.
 */
@RestController
@RequestMapping("/api/empleados")
@RequiredArgsConstructor
public class EmpleadoController {

    private final EmpleadoService empleadoService;

    @GetMapping
    public List<EmpleadoDTO> listar(@RequestParam(required = false) String documento) {
        return (documento == null || documento.isBlank())
                ? empleadoService.listar()
                : empleadoService.buscarPorDocumentoParcial(documento);
    }

    @GetMapping("/{id}")
    public EmpleadoDTO obtener(@PathVariable Long id) {
        return empleadoService.obtener(id);
    }

    @GetMapping("/documento/{numeroDocumento}")
    public EmpleadoDTO buscarPorDocumento(@PathVariable String numeroDocumento) {
        return empleadoService.buscarPorDocumento(numeroDocumento);
    }

    @GetMapping("/resumen")
    public ResumenDTO resumen() {
        return empleadoService.resumen();
    }

    @PostMapping
    public ResponseEntity<EmpleadoDTO> registrar(@Valid @RequestBody EmpleadoDTO dto) {
        return ResponseEntity.status(HttpStatus.CREATED).body(empleadoService.registrar(dto));
    }

    @PutMapping("/{id}")
    public EmpleadoDTO actualizar(@PathVariable Long id, @Valid @RequestBody EmpleadoDTO dto) {
        return empleadoService.actualizar(id, dto);
    }

    @DeleteMapping("/{id}")
    public MensajeResponse eliminar(@PathVariable Long id) {
        empleadoService.eliminar(id);
        return new MensajeResponse("Empleado eliminado correctamente");
    }
}
