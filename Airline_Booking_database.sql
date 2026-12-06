CREATE TABLE airport(
IATA_Code CHAR(3) PRIMARY KEY,
airport_name VARCHAR(200) NOT NULL,
airport_state VARCHAR(50),
airport_country VARCHAR(200) NOT NULL);

CREATE TABLE airline(
airline_code CHAR(3) PRIMARY KEY,
airline_name VARCHAR(100) NOT NULL,
country_of_origin VARCHAR(100));

CREATE TABLE customer(
emailID VARCHAR(200) PRIMARY KEY,
first_name VARCHAR(20) NOT NULL,
middle_name VARCHAR(20),
last_name VARCHAR(20) NOT NULL,
IATA_Code CHAR(3) NOT NULL,
FOREIGN KEY(IATA_code) REFERENCES airport(IATA_Code)
);

CREATE TABLE address(
address_ID INT PRIMARY KEY,
street VARCHAR(225) NOT NULL,
city VARCHAR(100) NOT NULL,
state VARCHAR(50) NOT NULL,
zipcode VARCHAR(10) NOT NULL, 
country VARCHAR(50) NOT NULL,
emailID VARCHAR(200) REFERENCES customer);

CREATE TABLE credit_card(
card_no VARCHAR(25) PRIMARY KEY, 
cardholder_name VARCHAR(100) NOT NULL, 
expiration_date DATE NOT NULL, 
billing_address_ID INT REFERENCES address(address_ID), 
emailID VARCHAR (200) REFERENCES customer);

CREATE TABLE booking(
booking_id INT PRIMARY KEY, 
booking_date DATE NOT NULL, 
booking_status VARCHAR(50) NOT NULL, 
emailID VARCHAR(200) NOT NULL REFERENCES customer);

CREATE TABLE flight(
airline_code CHAR(3) NOT NULL REFERENCES airline, 
flight_number VARCHAR(10), 
flight_date DATE, 
departure_time TIME NOT NULL, 
arrival_time TIME NOT NULL, 
first_capacity INT, 
eco_capacity INT, 
departure_airport CHAR(3) NOT NULL REFERENCES airport(IATA_Code), 
arrival_airport CHAR(3) NOT NULL REFERENCES airport(IATA_Code),
PRIMARY KEY(airline_code, flight_number, flight_date));

CREATE TABLE fare(
airline_code CHAR(3) REFERENCES airline,
flight_number VARCHAR(10),
flight_date DATE, 
class VARCHAR(20), 
price DECIMAL(10, 2) NOT NULL,
PRIMARY KEY(airline_code, flight_number, flight_date, class),
FOREIGN KEY (airline_code, flight_number, flight_date)
	REFERENCES flight(airline_code, flight_number, flight_date));

CREATE TABLE booking_contains_flight(
booking_id INT,
airline_code CHAR(3), 
flight_number VARCHAR(10), 
flight_date DATE, 
card_no VARCHAR(25),
class VARCHAR(20),
PRIMARY KEY(booking_id, airline_code, flight_number, flight_date, card_no),
FOREIGN KEY(airline_code, flight_number, flight_date) 
	REFERENCES flight(airline_code, flight_number, flight_date) ON DELETE CASCADE,
FOREIGN KEY(booking_id) REFERENCES booking(booking_id) ON DELETE CASCADE,
FOREIGN KEY(card_no) REFERENCES credit_card(card_no) ON DELETE CASCADE);

INSERT INTO airport (IATA_Code, airport_name, airport_state, airport_country) VALUES
('JFK', 'John F. Kennedy International Airport', 'New York', 'United States'),
('LAX', 'Los Angeles International Airport', 'California', 'United States'),
('LHR', 'London Heathrow Airport', 'England', 'United Kingdom');


INSERT INTO airline (airline_code, airline_name, country_of_origin) VALUES
('UAL', 'United Airlines', 'United States'),
('BAW', 'British Airways', 'United Kingdom'),
('DLH', 'Lufthansa', 'Germany');


INSERT INTO customer (emailID, first_name, middle_name, last_name, IATA_Code) VALUES
('john.doe@email.com', 'John', 'Michael', 'Doe', 'JFK'),
('jane.smith@email.com', 'Jane', NULL, 'Smith', 'LAX'),
('alice.jones@email.com', 'Alice', 'Marie', 'Jones', 'LHR');


INSERT INTO address (address_ID, street, city, state, zipcode, country, emailID) VALUES
(1, '123 Main St', 'New York', 'NY', '10001', 'United States', 'john.doe@email.com'),
(2, '456 Sunset Blvd', 'Los Angeles', 'CA', '90028', 'United States', 'jane.smith@email.com'),
(3, '789 High St', 'London', 'Greater London', 'W1D 4BS', 'United Kingdom', 'alice.jones@email.com');


INSERT INTO credit_card (card_no, cardholder_name, expiration_date, billing_address_ID, emailID) VALUES
('1234567890123456', 'John M Doe', '2029-12-31', 1, 'john.doe@email.com'),
('2345678901234567', 'Jane Smith', '2028-06-30', 2, 'jane.smith@email.com'),
('3456789012345678', 'Alice M Jones', '2030-03-31', 3, 'alice.jones@email.com');


INSERT INTO booking (booking_id, booking_date, booking_status, emailID) VALUES
(101, '2026-11-01', 'Confirmed', 'john.doe@email.com'),
(102, '2026-11-02', 'Confirmed', 'jane.smith@email.com'),
(103, '2026-11-03', 'Pending', 'alice.jones@email.com');



INSERT INTO flight (airline_code, flight_number, flight_date, departure_time, arrival_time, first_capacity, eco_capacity, departure_airport, arrival_airport) VALUES
('UAL', 'UA100', '2026-12-01', '08:00:00', '11:30:00', 20, 150, 'JFK', 'LAX'),
('BAW', 'BA200', '2026-12-02', '18:00:00', '06:30:00', 14, 200, 'LAX', 'LHR'),
('UAL', 'UA300', '2026-12-03', '10:00:00', '22:00:00', 30, 180, 'JFK', 'LHR');



INSERT INTO fare (airline_code, flight_number, flight_date, class, price) VALUES
('UAL', 'UA100', '2026-12-01', 'Economy', 250.00),
('UAL', 'UA100', '2026-12-01', 'First', 800.00),
('BAW', 'BA200', '2026-12-02', 'Economy', 450.00);



INSERT INTO booking_contains_flight (booking_id, airline_code, flight_number, flight_date, card_no, class) VALUES
(101, 'UAL', 'UA100', '2026-12-01', '1234567890123456', 'First'),
(102, 'BAW', 'BA200', '2026-12-02', '2345678901234567', 'Economy'),
(103, 'UAL', 'UA100', '2026-12-01', '3456789012345678', 'Economy');







