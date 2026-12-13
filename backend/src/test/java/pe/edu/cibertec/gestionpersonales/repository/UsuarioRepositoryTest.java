package pe.edu.cibertec.gestionpersonales.repository;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import pe.edu.cibertec.gestionpersonales.entity.Usuario;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Verifica que el password del usuario se persiste cifrado con BCrypt.
 */
@DataJpaTest
class UsuarioRepositoryTest {

    @Autowired
    private UsuarioRepository usuarioRepository;

    private final BCryptPasswordEncoder encoder = new BCryptPasswordEncoder();

    @Test
    @DisplayName("El password se guarda cifrado (BCrypt) y se valida con matches()")
    void passwordCifrado() {
        usuarioRepository.save(Usuario.builder().correo("lurgiayupa@gmail.com")
                .password(encoder.encode("123")).nombre("Lurgia Yupa").build());

        Usuario u = usuarioRepository.findByCorreoIgnoreCase("LurgiaYupa@gmail.com").orElseThrow();

        assertThat(u.getPassword()).isNotEqualTo("123").startsWith("$2a$").hasSize(60);
        assertThat(encoder.matches("123", u.getPassword())).isTrue();
        assertThat(encoder.matches("1234", u.getPassword())).isFalse();
    }
}
