package pe.edu.cibertec.gestionpersonales.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import pe.edu.cibertec.gestionpersonales.entity.Usuario;

import java.util.Optional;

public interface UsuarioRepository extends JpaRepository<Usuario, Long> {

    Optional<Usuario> findByCorreoIgnoreCase(String correo);

    boolean existsByCorreoIgnoreCase(String correo);
}
