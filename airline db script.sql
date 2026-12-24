CREATE DATABASE airline_db;
USE airline_db;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    password VARCHAR(255),
    role VARCHAR(20)
);

CREATE TABLE airports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    city VARCHAR(100),
    code VARCHAR(10)
);

CREATE TABLE airplanes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    model VARCHAR(100),
    total_seats INT
);

CREATE TABLE flights (
    id INT AUTO_INCREMENT PRIMARY KEY,
    flight_number VARCHAR(20),
    source INT,
    destination INT,
    departure_time DATETIME,
    arrival_time DATETIME,
    airplane_id INT
);

CREATE TABLE bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    flight_id INT,
    seat_number VARCHAR(10),
    booking_date DATETIME,
    ticket_number VARCHAR(50),
    status VARCHAR(20) DEFAULT 'CONFIRMED'
);

INSERT INTO airports (name, city, code)
VALUES
("Chhatrapati Shivaji International Airport", "Mumbai", "BOM"),
("Indira Gandhi International Airport", "Delhi", "DEL"),
("Kempegowda International Airport","Banglore", "BLR"),
("Rajiv Gandhi International Airport", "Hyderabad", "HYD"),
('Mumbai Airport','Mumbai','BOM'),
('Delhi Airport','Delhi','DEL');

INSERT INTO airplanes (model, total_seats)
VALUES
('Airbus A320',180),
('Boeing 737', 160);

INSERT INTO flights
(flight_number, source, destination, departure_time, arrival_time, airplane_id)
VALUES
('AI101',1,2,'2026-5-20 10:30:00','2026-5-20 12:30:00',1),
('AI205',1,2,'2026-5-20 15:00:00','2026-5-20 17:00:00',1),
('AI330',2,3,'2026-5-20 11:00:00','2026-5-20 13:00:00',1);

INSERT INTO users (name, email, password, role)
VALUES
('Admin', 'admin@airline.com', 'admin1234', 'admin');

SELECT * FROM airports;
SELECT * FROM airplanes;
SELECT * FROM flights;
SELECT * FROM users;
SELECT * FROM bookings;

UPDATE users SET role = "admin" where email = "kp13062003@gmail.com";

SELECT * FROM users;
