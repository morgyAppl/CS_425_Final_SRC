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

ALTER USER postgres with PASSWORD '1234';

-- 1. AIRPORT (10 new rows)
INSERT INTO airport (IATA_Code, airport_name, airport_state, airport_country) VALUES
('ORD', 'O''Hare International Airport', 'Illinois', 'United States'),
('ATL', 'Hartsfield-Jackson Atlanta International Airport', 'Georgia', 'United States'),
('DFW', 'Dallas Fort Worth International Airport', 'Texas', 'United States'),
('DEN', 'Denver International Airport', 'Colorado', 'United States'),
('SFO', 'San Francisco International Airport', 'California', 'United States'),
('CDG', 'Charles de Gaulle Airport', 'Ile-de-France', 'France'),
('FRA', 'Frankfurt Airport', 'Hesse', 'Germany'),
('HND', 'Tokyo Haneda Airport', 'Tokyo', 'Japan'),
('DXB', 'Dubai International Airport', 'Dubai', 'United Arab Emirates'),
('YYZ', 'Toronto Pearson International Airport', 'Ontario', 'Canada');

-- 2. AIRLINE (10 new rows)
INSERT INTO airline (airline_code, airline_name, country_of_origin) VALUES
('DAL', 'Delta Air Lines', 'United States'),
('AAL', 'American Airlines', 'United States'),
('AFR', 'Air France', 'France'),
('ANA', 'All Nippon Airways', 'Japan'),
('UAE', 'Emirates', 'United Arab Emirates'),
('ACA', 'Air Canada', 'Canada'),
('SWA', 'Southwest Airlines', 'United States'),
('QFA', 'Qantas', 'Australia'),
('SIA', 'Singapore Airlines', 'Singapore'),
('KLM', 'KLM Royal Dutch Airlines', 'Netherlands');

-- 3. CUSTOMER (10 new rows)
INSERT INTO customer (emailID, first_name, middle_name, last_name, IATA_Code) VALUES
('bob.brown@email.com', 'Robert', 'James', 'Brown', 'ORD'),
('carol.white@email.com', 'Carol', NULL, 'White', 'ATL'),
('david.green@email.com', 'David', 'Lee', 'Green', 'DFW'),
('emma.wilson@email.com', 'Emma', 'Grace', 'Wilson', 'SFO'),
('frank.miller@email.com', 'Frank', NULL, 'Miller', 'DEN'),
('grace.taylor@email.com', 'Grace', 'Ann', 'Taylor', 'CDG'),
('henry.anderson@email.com', 'Henry', 'Thomas', 'Anderson', 'FRA'),
('ivy.thomas@email.com', 'Ivy', NULL, 'Thomas', 'HND'),
('jack.jackson@email.com', 'Jack', 'William', 'Jackson', 'DXB'),
('kelly.martin@email.com', 'Kelly', 'Rose', 'Martin', 'YYZ');

-- 4. ADDRESS (10 new rows)
INSERT INTO address (address_ID, street, city, state, zipcode, country, emailID) VALUES
(4, '233 S Wacker Dr', 'Chicago', 'IL', '60606', 'United States', 'bob.brown@email.com'),
(5, '100 Peachtree St', 'Atlanta', 'GA', '30303', 'United States', 'carol.white@email.com'),
(6, '500 Elm St', 'Dallas', 'TX', '75202', 'United States', 'david.green@email.com'),
(7, '742 Market St', 'San Francisco', 'CA', '94102', 'United States', 'emma.wilson@email.com'),
(8, '1600 Broadway', 'Denver', 'CO', '80202', 'United States', 'frank.miller@email.com'),
(9, '15 Rue de Rivoli', 'Paris', 'Ile-de-France', '75001', 'France', 'grace.taylor@email.com'),
(10, '42 Zeil', 'Frankfurt', 'Hesse', '60313', 'Germany', 'henry.anderson@email.com'),
(11, '1-1-1 Marunouchi', 'Tokyo', 'Tokyo', '100-0005', 'Japan', 'ivy.thomas@email.com'),
(12, '88 Sheikh Zayed Rd', 'Dubai', 'Dubai', '00000', 'United Arab Emirates', 'jack.jackson@email.com'),
(13, '290 Bremner Blvd', 'Toronto', 'ON', 'M5V 3L9', 'Canada', 'kelly.martin@email.com');

-- 5. CREDIT_CARD (10 new rows)
INSERT INTO credit_card (card_no, cardholder_name, expiration_date, billing_address_ID, emailID) VALUES
('4567890123456789', 'Robert J Brown', '2028-11-30', 4, 'bob.brown@email.com'),
('5678901234567890', 'Carol White', '2029-05-31', 5, 'carol.white@email.com'),
('6789012345678901', 'David L Green', '2027-09-30', 6, 'david.green@email.com'),
('7890123456789012', 'Emma G Wilson', '2030-01-31', 7, 'emma.wilson@email.com'),
('8901234567890123', 'Frank Miller', '2028-08-31', 8, 'frank.miller@email.com'),
('9012345678901234', 'Grace A Taylor', '2029-10-31', 9, 'grace.taylor@email.com'),
('1111222233334444', 'Henry T Anderson', '2027-12-31', 10, 'henry.anderson@email.com'),
('2222333344445555', 'Ivy Thomas', '2031-04-30', 11, 'ivy.thomas@email.com'),
('3333444455556666', 'Jack W Jackson', '2028-07-31', 12, 'jack.jackson@email.com'),
('4444555566667777', 'Kelly R Martin', '2029-02-28', 13, 'kelly.martin@email.com');

-- 6. BOOKING (10 new rows)
INSERT INTO booking (booking_id, booking_date, booking_status, emailID) VALUES
(104, '2026-11-04', 'Confirmed', 'bob.brown@email.com'),
(105, '2026-11-05', 'Confirmed', 'carol.white@email.com'),
(106, '2026-11-06', 'Cancelled', 'david.green@email.com'),
(107, '2026-11-07', 'Confirmed', 'emma.wilson@email.com'),
(108, '2026-11-08', 'Pending', 'frank.miller@email.com'),
(109, '2026-11-09', 'Confirmed', 'grace.taylor@email.com'),
(110, '2026-11-10', 'Confirmed', 'henry.anderson@email.com'),
(111, '2026-11-11', 'Confirmed', 'ivy.thomas@email.com'),
(112, '2026-11-12', 'Pending', 'jack.jackson@email.com'),
(113, '2026-11-13', 'Confirmed', 'kelly.martin@email.com');

-- 7. FLIGHT (10 new rows)
INSERT INTO flight (airline_code, flight_number, flight_date, departure_time, arrival_time, first_capacity, eco_capacity, departure_airport, arrival_airport) VALUES
('DAL', 'DL400', '2026-12-04', '09:00:00', '12:15:00', 16, 160, 'ORD', 'ATL'),
('AAL', 'AA500', '2026-12-05', '13:30:00', '16:00:00', 20, 140, 'DFW', 'DEN'),
('AFR', 'AF600', '2026-12-06', '17:45:00', '08:15:00', 12, 220, 'SFO', 'CDG'),
('DLH', 'LH700', '2026-12-07', '11:20:00', '13:00:00', 18, 150, 'FRA', 'LHR'),
('ANA', 'NH800', '2026-12-08', '14:00:00', '17:30:00', 10, 210, 'HND', 'LAX'),
('UAE', 'EK900', '2026-12-09', '02:30:00', '07:45:00', 14, 280, 'DXB', 'JFK'),
('ACA', 'AC110', '2026-12-10', '07:15:00', '09:00:00', 12, 130, 'YYZ', 'ORD'),
('SWA', 'WN220', '2026-12-11', '15:10:00', '16:45:00', 0, 175, 'DEN', 'DFW'),
('KLM', 'KL330', '2026-12-12', '19:00:00', '20:30:00', 16, 140, 'CDG', 'FRA'),
('UAL', 'UA440', '2026-12-13', '06:45:00', '10:15:00', 24, 180, 'SFO', 'ORD');

-- 8. FARE (10 new rows)
INSERT INTO fare (airline_code, flight_number, flight_date, class, price) VALUES
('DAL', 'DL400', '2026-12-04', 'Economy', 180.00),
('DAL', 'DL400', '2026-12-04', 'First', 520.00),
('AAL', 'AA500', '2026-12-05', 'Economy', 150.00),
('AFR', 'AF600', '2026-12-06', 'Economy', 680.00),
('AFR', 'AF600', '2026-12-06', 'First', 2400.00),
('DLH', 'LH700', '2026-12-07', 'Economy', 210.00),
('ANA', 'NH800', '2026-12-08', 'First', 3100.00),
('UAE', 'EK900', '2026-12-09', 'Economy', 950.00),
('ACA', 'AC110', '2026-12-10', 'Economy', 195.00),
('UAL', 'UA440', '2026-12-13', 'First', 640.00);

-- 9. BOOKING_CONTAINS_FLIGHT (10 new rows)
INSERT INTO booking_contains_flight (booking_id, airline_code, flight_number, flight_date, card_no, class) VALUES
(104, 'DAL', 'DL400', '2026-12-04', '4567890123456789', 'Economy'),
(105, 'DAL', 'DL400', '2026-12-04', '5678901234567890', 'First'),
(106, 'AAL', 'AA500', '2026-12-05', '6789012345678901', 'Economy'),
(107, 'AFR', 'AF600', '2026-12-06', '7890123456789012', 'First'),
(108, 'DLH', 'LH700', '2026-12-07', '8901234567890123', 'Economy'),
(109, 'AFR', 'AF600', '2026-12-06', '9012345678901234', 'Economy'),
(110, 'DLH', 'LH700', '2026-12-07', '1111222233334444', 'Economy'),
(111, 'ANA', 'NH800', '2026-12-08', '2222333344445555', 'First'),
(112, 'UAE', 'EK900', '2026-12-09', '3333444455556666', 'Economy'),
(113, 'ACA', 'AC110', '2026-12-10', '4444555566667777', 'Economy');




