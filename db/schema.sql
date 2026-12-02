-- Esquema de la base de datos del CRM (MySQL 8)
-- Diccionario de datos: apartado 4.2 del ERS.
-- Regla RN-6: al eliminar una empresa se eliminan sus contactos, oportunidades
-- e interacciones; al eliminar un contacto sus interacciones se conservan sin contacto.

CREATE DATABASE IF NOT EXISTS crm CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE crm;

CREATE TABLE IF NOT EXISTS usuario (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  nombre        VARCHAR(80)  NOT NULL,
  email         VARCHAR(120) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  creado_en     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS empresa (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  usuario_id INT          NOT NULL,
  nombre     VARCHAR(120) NOT NULL,
  sector     VARCHAR(80)  NULL,
  telefono   VARCHAR(20)  NULL,
  email      VARCHAR(120) NULL,
  notas      TEXT         NULL,
  creado_en  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (usuario_id) REFERENCES usuario(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS contacto (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  usuario_id INT          NOT NULL,
  empresa_id INT          NOT NULL,
  nombre     VARCHAR(120) NOT NULL,
  cargo      VARCHAR(80)  NULL,
  email      VARCHAR(120) NULL,
  telefono   VARCHAR(20)  NULL,
  creado_en  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (usuario_id) REFERENCES usuario(id) ON DELETE CASCADE,
  FOREIGN KEY (empresa_id) REFERENCES empresa(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS pipeline (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  usuario_id INT         NOT NULL,
  nombre     VARCHAR(80) NOT NULL,
  creado_en  DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (usuario_id) REFERENCES usuario(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS oportunidad (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  usuario_id INT           NOT NULL,
  empresa_id INT           NOT NULL,
  pipeline_id INT          NOT NULL,
  titulo     VARCHAR(120)  NOT NULL,
  importe    DECIMAL(10,2) NOT NULL DEFAULT 0,
  etapa      ENUM('pendiente','contactado','interesado','propuesta','ganado','perdido')
             NOT NULL DEFAULT 'pendiente',
  proxima_fecha DATE         NULL,
  proxima_texto VARCHAR(160) NULL,
  creado_en  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CHECK (importe >= 0),
  FOREIGN KEY (usuario_id) REFERENCES usuario(id) ON DELETE CASCADE,
  FOREIGN KEY (empresa_id) REFERENCES empresa(id) ON DELETE CASCADE,
  FOREIGN KEY (pipeline_id) REFERENCES pipeline(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS nota_oportunidad (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  usuario_id     INT  NOT NULL,
  oportunidad_id INT  NOT NULL,
  texto          TEXT NOT NULL,
  creado_en      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (usuario_id)     REFERENCES usuario(id)     ON DELETE CASCADE,
  FOREIGN KEY (oportunidad_id) REFERENCES oportunidad(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS interaccion (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  usuario_id  INT  NOT NULL,
  empresa_id  INT  NOT NULL,
  contacto_id INT  NULL,
  tipo        ENUM('llamada','correo','reunion','nota') NOT NULL,
  fecha       DATE NOT NULL,
  descripcion TEXT NOT NULL,
  creado_en   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (usuario_id)  REFERENCES usuario(id)  ON DELETE CASCADE,
  FOREIGN KEY (empresa_id)  REFERENCES empresa(id)  ON DELETE CASCADE,
  FOREIGN KEY (contacto_id) REFERENCES contacto(id) ON DELETE SET NULL
) ENGINE=InnoDB;
