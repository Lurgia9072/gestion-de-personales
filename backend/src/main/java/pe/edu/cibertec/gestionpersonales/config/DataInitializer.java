package pe.edu.cibertec.gestionpersonales.config;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.CommandLineRunner;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;
import pe.edu.cibertec.gestionpersonales.entity.Cargo;
import pe.edu.cibertec.gestionpersonales.entity.Empleado;
import pe.edu.cibertec.gestionpersonales.entity.Usuario;
import pe.edu.cibertec.gestionpersonales.repository.CargoRepository;
import pe.edu.cibertec.gestionpersonales.repository.EmpleadoRepository;
import pe.edu.cibertec.gestionpersonales.repository.UsuarioRepository;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;

/**
 * Carga inicial: usuario administrador (password cifrado con BCrypt),
 * catalogo de cargos y algunos empleados de ejemplo.
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class DataInitializer implements CommandLineRunner {

    private final UsuarioRepository usuarioRepository;
    private final CargoRepository cargoRepository;
    private final EmpleadoRepository empleadoRepository;
    private final PasswordEncoder passwordEncoder;

    @Value("${app.admin.correo}")
    private String adminCorreo;
    @Value("${app.admin.password}")
    private String adminPassword;
    @Value("${app.admin.nombre}")
    private String adminNombre;

    @Override
    @Transactional
    public void run(String... args) {
        if (!usuarioRepository.existsByCorreoIgnoreCase(adminCorreo)) {
            usuarioRepository.save(Usuario.builder()
                    .correo(adminCorreo)
                    .password(passwordEncoder.encode(adminPassword))
                    .nombre(adminNombre)
                    .rol("ADMIN")
                    .build());
            log.info("Usuario administrador creado: {}", adminCorreo);
        }

        if (cargoRepository.count() == 0) {
            List<Cargo> cargos = cargoRepository.saveAll(List.of(
                    cargo("Gerente General", "Gerencia", "Dirige y representa a la organizacion", 9000, 15000),
                    cargo("Jefe de Recursos Humanos", "Recursos Humanos", "Gestiona el talento y la planilla", 5500, 8500),
                    cargo("Analista de Sistemas", "Tecnologia", "Analiza y disena soluciones de software", 3800, 6000),
                    cargo("Desarrollador Web", "Tecnologia", "Construye aplicaciones web y servicios REST", 3000, 5500),
                    cargo("Contador", "Finanzas", "Registra operaciones contables y tributarias", 3200, 5000),
                    cargo("Asistente Administrativo", "Administracion", "Apoya en tareas administrativas", 1300, 2200)
            ));
            if (empleadoRepository.count() == 0) {
                empleadoRepository.saveAll(List.of(
                        empleado("DNI", "45781236", "Carlos Alberto", "Ramirez Soto", "cramirez@empresa.pe", "987654321", cargos.get(0), 12000, "2019-03-01", "1982-05-14"),
                        empleado("DNI", "70451289", "Ana Lucia", "Torres Vega", "atorres@empresa.pe", "956321478", cargos.get(1), 7000, "2020-07-15", "1988-11-02"),
                        empleado("DNI", "72345610", "Miguel Angel", "Quispe Huaman", "mquispe@empresa.pe", "912345678", cargos.get(2), 4800, "2021-02-10", "1994-01-23"),
                        empleado("DNI", "74512398", "Rosa Elena", "Flores Mendoza", "rflores@empresa.pe", "998877665", cargos.get(3), 4200, "2022-09-05", "1997-08-30"),
                        empleado("CE", "001245789", "Daniel", "Gutierrez Perez", "dgutierrez@empresa.pe", "934567812", cargos.get(3), 3900, "2023-04-17", "1996-03-11"),
                        empleado("DNI", "46987123", "Patricia", "Chavez Rojas", "pchavez@empresa.pe", "976543210", cargos.get(4), 4100, "2020-01-20", "1990-12-05"),
                        empleado("DNI", "75896321", "Jose Luis", "Mamani Cruz", "jmamani@empresa.pe", "945612378", cargos.get(5), 1800, "2024-06-03", "2000-07-19")
                ));
            }
            log.info("Datos de ejemplo cargados");
        }
    }

    private Cargo cargo(String nombre, String area, String desc, int min, int max) {
        return Cargo.builder().nombre(nombre).area(area).descripcion(desc)
                .salarioMinimo(BigDecimal.valueOf(min)).salarioMaximo(BigDecimal.valueOf(max)).build();
    }

    private Empleado empleado(String tipo, String doc, String nombres, String apellidos, String correo,
                              String tel, Cargo cargo, int salario, String ingreso, String nacimiento) {
        return Empleado.builder().tipoDocumento(tipo).numeroDocumento(doc).nombres(nombres)
                .apellidos(apellidos).correo(correo).telefono(tel).direccion("Lima, Peru")
                .cargo(cargo).salario(BigDecimal.valueOf(salario))
                .fechaIngreso(LocalDate.parse(ingreso)).fechaNacimiento(LocalDate.parse(nacimiento))
                .estado("ACTIVO").build();
    }
}
