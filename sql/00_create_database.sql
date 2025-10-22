-- DDL: create database and user (run with an admin account one-time)
CREATE DATABASE IF NOT EXISTS capstone CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'capstone'@'%' IDENTIFIED BY 'capstone_pw';
GRANT ALL PRIVILEGES ON capstone.* TO 'capstone'@'%';
FLUSH PRIVILEGES;
