-- Skin Analysis - MySQL Schema
-- Optimized for 10 users, ~500 analyses per user

CREATE DATABASE IF NOT EXISTS skin_analysis
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE skin_analysis;

CREATE TABLE IF NOT EXISTS users (
    id            INT           PRIMARY KEY AUTO_INCREMENT,
    username      VARCHAR(50)   NOT NULL UNIQUE,
    password_hash VARCHAR(255)  NOT NULL,
    created_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS analysis_history (
    id               INT         PRIMARY KEY AUTO_INCREMENT,
    user_id          INT         NOT NULL,
    analysis_date    DATE        NOT NULL,
    skin_score       TINYINT     NOT NULL CHECK (skin_score BETWEEN 0 AND 100),
    acne_score       TINYINT     NOT NULL CHECK (acne_score BETWEEN 0 AND 100),
    darkcircle_score TINYINT     NOT NULL CHECK (darkcircle_score BETWEEN 0 AND 100),
    skin_tone        VARCHAR(20) NOT NULL,
    image_path       VARCHAR(255) NOT NULL,
    notes            VARCHAR(500) DEFAULT '',
    created_at       DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS reports (
    id          INT           PRIMARY KEY AUTO_INCREMENT,
    user_id     INT           NOT NULL,
    analysis_id INT           NOT NULL UNIQUE,
    pdf_path    VARCHAR(255)  NOT NULL,
    created_at  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (analysis_id) REFERENCES analysis_history(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Indexes
CREATE INDEX idx_analysis_user_date
    ON analysis_history(user_id, analysis_date DESC);

CREATE UNIQUE INDEX idx_analysis_user_day
    ON analysis_history(user_id, analysis_date);

CREATE INDEX idx_reports_user
    ON reports(user_id, created_at DESC);
