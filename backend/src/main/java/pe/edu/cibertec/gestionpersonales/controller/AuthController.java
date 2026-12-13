package pe.edu.cibertec.gestionpersonales.controller;

import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;
import pe.edu.cibertec.gestionpersonales.dto.LoginRequest;
import pe.edu.cibertec.gestionpersonales.dto.LoginResponse;
import pe.edu.cibertec.gestionpersonales.service.AuthService;

import java.util.Map;

/**
 * Servicio web REST de login.
 */
@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
public class AuthController {

    private final AuthService authService;

    /** POST /api/auth/login  -> valida correo/password (BCrypt) y devuelve un JWT. */
    @PostMapping("/login")
    public ResponseEntity<LoginResponse> login(@Valid @RequestBody LoginRequest request) {
        return ResponseEntity.ok(authService.login(request));
    }

    /** GET /api/auth/me -> datos del usuario autenticado. */
    @GetMapping("/me")
    public ResponseEntity<Map<String, Object>> me(Authentication auth) {
        return ResponseEntity.ok(Map.of("correo", auth.getName(), "roles", auth.getAuthorities()));
    }
}
