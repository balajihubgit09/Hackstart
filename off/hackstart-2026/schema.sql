CREATE DATABASE IF NOT EXISTS hackstart CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE hackstart;

CREATE TABLE IF NOT EXISTS registrations (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    student_name VARCHAR(100) NOT NULL,
    email VARCHAR(254) NOT NULL,
    track ENUM('App Mavericks', 'Social Impact', 'Smart Solutions') NOT NULL,
    registered_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_registration_email (email)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS checkins (
    registration_id BIGINT UNSIGNED NOT NULL PRIMARY KEY,
    checked_in_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (registration_id) REFERENCES registrations(id) ON DELETE CASCADE
) ENGINE=InnoDB;
