package pe.edu.cibertec.gestionpersonales;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.autoconfigure.security.servlet.UserDetailsServiceAutoConfiguration;

@SpringBootApplication(exclude = UserDetailsServiceAutoConfiguration.class)
public class GestionPersonalesApplication {

    public static void main(String[] args) {
        SpringApplication.run(GestionPersonalesApplication.class, args);
    }
}
