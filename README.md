# Gestión de Personales

Sistema web de gestión de empleados (registro, edición de datos personales, eliminación, búsqueda por documento y consulta de cargos y salarios).

**Curso:** Desarrollo de Aplicaciones Web I · **Ciclo:** Quinto · **Grupo 5**, IES CIBERTEC

| Capa | Tecnología |
|------|------------|
| Backend | Java 17, Spring Boot 3.4, Spring MVC (REST), Spring Data JPA, Spring Security (BCryptPasswordEncoder + JWT), Lombok, Bean Validation |
| Base de datos | MySQL 8 |
| Frontend | Angular 19 (componentes standalone, signals, Reactive Forms, HttpClient e interceptores) |
| Pruebas | JUnit 5, Spring Boot Test (`@DataJpaTest`, MockMvc), Mockito, H2 en memoria |

## Estructura

```
gestion-de-personales/
├── backend/     API REST Spring Boot (puerto 8080)
├── frontend/    Aplicación Angular (puerto 4200)
├── database/    Script SQL de la base de datos
└── docs/        Informe, presentación, diagramas y capturas
```

## Requisitos

- JDK 17 o superior y Maven 3.9+
- Node.js 20+ y npm
- MySQL 8 (usuario `root`, contraseña `root`; se puede cambiar en `backend/src/main/resources/application.properties`)

## Ejecución

1. **Base de datos** (opcional: la aplicación crea la BD y las tablas automáticamente):
   ```bash
   mysql -u root -p < database/script_bd_gestion_personales.sql
   ```
2. **Backend**
   ```bash
   cd backend
   mvn spring-boot:run
   ```
3. **Frontend**
   ```bash
   cd frontend
   npm install
   npm start
   ```
4. Abrir http://localhost:4200 e ingresar con:
   - **Correo:** `lurgiayupa@gmail.com`
   - **Contraseña:** `123`

   El usuario se guarda en la tabla `usuario` con la contraseña cifrada con BCrypt.

## Pruebas

```bash
cd backend
mvn test
```

Hay 19 pruebas: las de la capa de acceso a datos (insertar, actualizar, eliminar y listar en Empleado y Cargo, y el cifrado BCrypt del usuario), las reglas de negocio del servicio y la integración del login REST.

## Endpoints REST

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/auth/login` | Login: valida el correo y la contraseña (BCrypt) y devuelve un JWT |
| GET | `/api/empleados` | Lista los empleados (`?documento=` para un filtro parcial) |
| GET | `/api/empleados/{id}` | Obtiene un empleado |
| GET | `/api/empleados/documento/{numero}` | Busca un empleado por número de documento |
| GET | `/api/empleados/resumen` | Indicadores para el panel de inicio |
| POST | `/api/empleados` | Registra un empleado |
| PUT | `/api/empleados/{id}` | Actualiza los datos de un empleado |
| DELETE | `/api/empleados/{id}` | Elimina un empleado |
| GET | `/api/cargos` | Lista los cargos con su rango salarial, total de empleados y promedio |
| GET / POST / PUT / DELETE | `/api/cargos[/{id}]` | Mantenimiento de cargos |

Todos los endpoints, excepto el de login, requieren el encabezado `Authorization: Bearer <token>`.
