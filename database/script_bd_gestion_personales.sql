-- =============================================================
--  Gestión de Personales - Script de base de datos (MySQL 8)
--  Curso: Desarrollo de Aplicaciones Web I - Grupo 5 - CIBERTEC
--  Nota: Spring Data JPA también crea/actualiza las tablas de
--  forma automática (spring.jpa.hibernate.ddl-auto=update).
-- =============================================================
CREATE DATABASE IF NOT EXISTS bd_gestion_personales
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE bd_gestion_personales;

CREATE TABLE IF NOT EXISTS usuario (
  id_usuario     BIGINT       NOT NULL AUTO_INCREMENT,
  correo         VARCHAR(120) NOT NULL,
  password       VARCHAR(100) NOT NULL COMMENT 'Hash BCrypt',
  nombre         VARCHAR(100) NOT NULL,
  rol            VARCHAR(20)  NOT NULL DEFAULT 'ADMIN',
  activo         BIT(1)       NOT NULL DEFAULT b'1',
  ultimo_acceso  DATETIME(6)  NULL,
  CONSTRAINT pk_usuario PRIMARY KEY (id_usuario),
  CONSTRAINT uq_usuario_correo UNIQUE (correo)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS cargo (
  id_cargo        BIGINT        NOT NULL AUTO_INCREMENT,
  nombre          VARCHAR(80)   NOT NULL,
  area            VARCHAR(80)   NULL,
  descripcion     VARCHAR(250)  NULL,
  salario_minimo  DECIMAL(10,2) NOT NULL,
  salario_maximo  DECIMAL(10,2) NOT NULL,
  CONSTRAINT pk_cargo PRIMARY KEY (id_cargo),
  CONSTRAINT uq_cargo_nombre UNIQUE (nombre),
  CONSTRAINT ck_cargo_rango CHECK (salario_minimo <= salario_maximo)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS empleado (
  id_empleado          BIGINT        NOT NULL AUTO_INCREMENT,
  tipo_documento       VARCHAR(10)   NOT NULL,
  numero_documento     VARCHAR(15)   NOT NULL,
  nombres              VARCHAR(80)   NOT NULL,
  apellidos            VARCHAR(80)   NOT NULL,
  correo               VARCHAR(120)  NULL,
  telefono             VARCHAR(15)   NULL,
  direccion            VARCHAR(200)  NULL,
  fecha_nacimiento     DATE          NULL,
  fecha_ingreso        DATE          NOT NULL,
  salario              DECIMAL(10,2) NOT NULL,
  estado               VARCHAR(10)   NOT NULL DEFAULT 'ACTIVO',
  id_cargo             BIGINT        NOT NULL,
  fecha_registro       DATETIME(6)   NULL,
  fecha_actualizacion  DATETIME(6)   NULL,
  CONSTRAINT pk_empleado PRIMARY KEY (id_empleado),
  CONSTRAINT uq_empleado_documento UNIQUE (numero_documento),
  CONSTRAINT fk_empleado_cargo FOREIGN KEY (id_cargo) REFERENCES cargo (id_cargo)
) ENGINE=InnoDB;

-- Usuario administrador: lurgiayupa@gmail.com / 123  (password cifrado con BCrypt)
-- Al iniciar, la aplicación lo crea automáticamente si no existe (DataInitializer).
INSERT INTO usuario (correo, password, nombre, rol)
SELECT 'lurgiayupa@gmail.com', '$2a$10$flRTgfGs0oLh5I37KEYnpedTUu.0BqdUOr7vUftRtvqLwuiONPrZ2', 'Lurgia Yupa', 'ADMIN'
WHERE NOT EXISTS (SELECT 1 FROM usuario WHERE correo = 'lurgiayupa@gmail.com');

INSERT INTO cargo (nombre, area, descripcion, salario_minimo, salario_maximo)
SELECT * FROM (
  SELECT 'Gerente General' n, 'Gerencia' a, 'Dirige y representa a la organizacion' d, 9000 mi, 15000 ma UNION ALL
  SELECT 'Jefe de Recursos Humanos', 'Recursos Humanos', 'Gestiona el talento y la planilla', 5500, 8500 UNION ALL
  SELECT 'Analista de Sistemas', 'Tecnologia', 'Analiza y disena soluciones de software', 3800, 6000 UNION ALL
  SELECT 'Desarrollador Web', 'Tecnologia', 'Construye aplicaciones web y servicios REST', 3000, 5500 UNION ALL
  SELECT 'Contador', 'Finanzas', 'Registra operaciones contables y tributarias', 3200, 5000 UNION ALL
  SELECT 'Asistente Administrativo', 'Administracion', 'Apoya en tareas administrativas', 1300, 2200
) t WHERE NOT EXISTS (SELECT 1 FROM cargo);
