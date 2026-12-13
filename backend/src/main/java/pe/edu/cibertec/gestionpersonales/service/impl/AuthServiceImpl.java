package pe.edu.cibertec.gestionpersonales.service.impl;

import lombok.RequiredArgsConstructor;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.authentication.DisabledException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.edu.cibertec.gestionpersonales.dto.LoginRequest;
import pe.edu.cibertec.gestionpersonales.dto.LoginResponse;
import pe.edu.cibertec.gestionpersonales.entity.Usuario;
import pe.edu.cibertec.gestionpersonales.repository.UsuarioRepository;
import pe.edu.cibertec.gestionpersonales.security.JwtService;
import pe.edu.cibertec.gestionpersonales.service.AuthService;

import java.time.LocalDateTime;

@Service
@RequiredArgsConstructor
public class AuthServiceImpl implements AuthService {

    private static final String CREDENCIALES_INVALIDAS = "Correo o contraseña incorrectos";

    private final UsuarioRepository usuarioRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtService jwtService;

    @Override
    @Transactional
    public LoginResponse login(LoginRequest request) {
        Usuario usuario = usuarioRepository.findByCorreoIgnoreCase(request.correo().trim())
                .orElseThrow(() -> new BadCredentialsException(CREDENCIALES_INVALIDAS));

        // Se compara el texto plano contra el hash BCrypt almacenado en la BD
        if (!passwordEncoder.matches(request.password(), usuario.getPassword())) {
            throw new BadCredentialsException(CREDENCIALES_INVALIDAS);
        }
        if (!Boolean.TRUE.equals(usuario.getActivo())) {
            throw new DisabledException("El usuario se encuentra inactivo");
        }

        usuario.setUltimoAcceso(LocalDateTime.now());
        String token = jwtService.generarToken(usuario.getCorreo(), usuario.getRol());
        return new LoginResponse(token, "Bearer", jwtService.getExpiracionMs(),
                usuario.getCorreo(), usuario.getNombre(), usuario.getRol());
    }
}
