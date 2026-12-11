import psycopg2
from db import run_query, execute_query

# 1. Registration & login

def check_customer_exists(email):
    # checks if customer exists and returns their profie info
    query = "SELECT * FROM customer WHERE emailID = %s;"
    return run_query(query, (email,))

def check_airport_exists(iata_code):
    # check that home airport exists in the airport table.
    query = "SELECT * FROM airport WHERE IATA_Code = %s;"
    return run_query(query, (iata_code.upper(),))

def register_customer(email, first_name, middle_name, last_name, home_airport):
    # Register a new customer account
    # convert middle name string to none
    mid = middle_name.strip() if middle_name and middle_name.strip() else None

    query = "INSERT into customer (emailID, first_name, middle_name, last_name, IATA_Code) VALUES (%s, %s, %s, %s, %s)"
    execute_query(query,(email, first_name, mid, last_name, home_airport.upper()))

def get_customer_addressess(email):
    # retrieves all addresses belonging to a customr.

    query = """SELECT address_ID, street, city, state, zipcode, country
               FROM address
               WHERE emailID = %s
               ORDER BY address_ID;"""
    return run_query(query, (email,))

def add_address(email, street, city, state, zipcode, country):
    # adds new address an auto-generates the next address_ID.

    query = """INSERT INTO address (address_ID, street, city, state, zipcode, country, emailID)
            VALUES ((SELECT COALESCE(MAX(address_ID),0) + 1 FROM address), %s, %s, %s, %s, %s,%s);
            """

    execute_query(query, (street, city, state, str(zipcode), country, email))

def delete_address(address_id, email):
    # delete an address. Postgress will raise integrity error if a credit card uses this address as a billing address

    query = """DELETE from address WHERE address_ID = %s AND emailID = %s;"""

    try:
        execute_query(query, (address_id, email))
        return True, "Address successfully deleted."
    except psycopg2.IntegrityError:
        return False, "Cannot delete this address because it is linked to a credit card"
    except Exception as e:
        return False, f"Error deleting address: {e}"

def update_address(address_id, email, street, city, state, zipcode, country):

    # update an existing address belonging to the customer
    query = """UPDATE address
            SET street = %s, city =%s, state =%s, zipcode = %s, country = %s
            WHERE address_ID = %s and emailID = %s;"""
    execute_query(query, (street, city, state, str(zipcode), country, address_id, email))

def add_credit_card(card_no, cardholder_name, expiration_date, billing_address_id, email):
    # Adds a new credit card. Ensures the billing_address actuall belongs to the logged in customer

    # verify ownership of the billing address first
    verify_query = """ SELECT 1 FROM address WHERE address_ID = %s AND emailID= %s"""
    addr_df = run_query(verify_query, (billing_address_id, email))

    if addr_df.empty:
        raise ValueError("Invalid Billing Address: Address does not exists or belong to the account")

    query = """INSERT INTO credit_card(card_no, cardholder_name, expiration_date, billing_address_ID, emailID)
               VALUES(%s, %s, %s, %s, %s); """

    execute_query(query, (card_no, cardholder_name, expiration_date, billing_address_id, email))

def get_customer_cards(email):
    query = """
        SELECT c.card_no, c.cardholder_name, c.expiration_date, c.billing_address_ID
        FROM credit_card c
        WHERE c.emailID = %s;
    """
    return run_query(query, (email,))



def update_credit_card(card_no, email, cardholder_name, expiration_date, billing_address_id): 
    # updates cardholder name, expiration date, or billing address for an existing card.

    # verify ownership of new billing address
    verify_query = "SELECT 1 FROM address WHERE address_ID = %s AND emailID = %s;"

    addr_df = run_query(verify_query, (billing_address_id, email))

    if addr_df.empty:
        raise ValueError("Invalid Billing Adress ID: Address does not exist or belong to your account.")

    query = """UPDATE credit_card
            SET cardholder_name = %s, expiration_date = %s, billing_address_ID = %s
            WHERE card_no = %s and emailID = %s """

    execute_query(query, (cardholder_name, expiration_date, billing_address_id, card_no, email))


def delete_credit_card(card_no, emailID):

    # deletes a credit card belonging to the customer

    query ="""DELETE from credit_card WHERE card_no = %s AND emailID = %s; """
    execute_query(query, (card_no, emailID))



# 2. Flight Search

def search_direct_flights(departure_airport, arrival_airport, flight_date):
    # Search for direct flights between two airports on a specific date.

    query = """
        SELECT
            f.airline_code,
            a.airline_name,
            f.flight_number,
            f.flight_date,
            f.departure_airport,
            dep.airport_name AS departure_name,
            f.arrival_airport,
            arr.airport_name AS arrival_name,
            f.departure_time,
            f.arrival_time,

            f.first_capacity - (
                SELECT COUNT(*)
                FROM booking_contains_flight bcf
                JOIN booking b
                    ON b.booking_id = bcf.booking_id
                WHERE bcf.airline_code = f.airline_code
                  AND bcf.flight_number = f.flight_number
                  AND bcf.flight_date = f.flight_date
                  AND bcf.class = 'First'
                  AND b.booking_status <> 'Cancelled'
            ) AS first_seats_available,

            f.eco_capacity - (
                SELECT COUNT(*)
                FROM booking_contains_flight bcf
                JOIN booking b
                    ON b.booking_id = bcf.booking_id
                WHERE bcf.airline_code = f.airline_code
                  AND bcf.flight_number = f.flight_number
                  AND bcf.flight_date = f.flight_date
                  AND bcf.class = 'Economy'
                  AND b.booking_status <> 'Cancelled'
            ) AS economy_seats_available,

            fa.class,
            fa.price

        FROM flight f

        JOIN airline a
            ON f.airline_code = a.airline_code

        JOIN airport dep
            ON f.departure_airport = dep.IATA_Code

        JOIN airport arr
            ON f.arrival_airport = arr.IATA_Code

        JOIN fare fa
            ON f.airline_code = fa.airline_code
            AND f.flight_number = fa.flight_number
            AND f.flight_date = fa.flight_date

        WHERE f.departure_airport = %s
          AND f.arrival_airport = %s
          AND f.flight_date = %s

          AND (
              (fa.class = 'Economy' AND f.eco_capacity > (
                  SELECT COUNT(*)
                  FROM booking_contains_flight bcf
                  JOIN booking b ON b.booking_id = bcf.booking_id
                  WHERE bcf.airline_code = f.airline_code
                    AND bcf.flight_number = f.flight_number
                    AND bcf.flight_date = f.flight_date
                    AND bcf.class = 'Economy'
                    AND b.booking_status <> 'Cancelled'
              ))
              OR
              (fa.class = 'First' AND f.first_capacity > (
                  SELECT COUNT(*)
                  FROM booking_contains_flight bcf
                  JOIN booking b ON b.booking_id = bcf.booking_id
                  WHERE bcf.airline_code = f.airline_code
                    AND bcf.flight_number = f.flight_number
                    AND bcf.flight_date = f.flight_date
                    AND bcf.class = 'First'
                    AND b.booking_status <> 'Cancelled'
              ))
          )

        ORDER BY fa.price;
    """

    return run_query(
        query,
        (departure_airport.upper(),
         arrival_airport.upper(),
         flight_date)
    )

def search_one_stop_connections(
        departure_airport,
        destination_airport,
        flight_date,
        max_price=None,
        max_duration_hours=None,
        sort_by="price"):

    # Search for connections consisting of two flights.


    order_column = (
        "total_duration_minutes"
        if sort_by == "duration"
        else "total_price"
    )

    query = f"""
        WITH available_flights AS (
            SELECT
                f.airline_code,
                f.flight_number,
                f.flight_date,
                f.departure_airport,
                f.arrival_airport,
                f.departure_time,
                f.arrival_time,
                fa.class,
                fa.price,

                CASE
                    WHEN fa.class = 'Economy' THEN
                        f.eco_capacity - (
                            SELECT COUNT(*)
                            FROM booking_contains_flight bcf
                            JOIN booking b
                                ON b.booking_id = bcf.booking_id
                            WHERE bcf.airline_code = f.airline_code
                              AND bcf.flight_number = f.flight_number
                              AND bcf.flight_date = f.flight_date
                              AND bcf.class = fa.class
                              AND b.booking_status <> 'Cancelled'
                        )
                    WHEN fa.class = 'First' THEN
                        f.first_capacity - (
                            SELECT COUNT(*)
                            FROM booking_contains_flight bcf
                            JOIN booking b
                                ON b.booking_id = bcf.booking_id
                            WHERE bcf.airline_code = f.airline_code
                              AND bcf.flight_number = f.flight_number
                              AND bcf.flight_date = f.flight_date
                              AND bcf.class = fa.class
                              AND b.booking_status <> 'Cancelled'
                        )
                END AS seats_available

            FROM flight f
            JOIN fare fa
                ON f.airline_code = fa.airline_code
                AND f.flight_number = fa.flight_number
                AND f.flight_date = fa.flight_date
        ),

        connections AS (
            SELECT
                f1.airline_code AS airline1,
                f1.flight_number AS flight1,
                f1.flight_date AS date1,

                f2.airline_code AS airline2,
                f2.flight_number AS flight2,
                f2.flight_date AS date2,

                f1.departure_airport,
                f2.arrival_airport,

                f1.departure_time AS start_time,
                f2.arrival_time AS end_time,

                f1.class AS class1,
                f2.class AS class2,

                f1.price + f2.price AS total_price,

                (
                    EXTRACT(EPOCH FROM (
                        (f2.flight_date + f2.arrival_time)
                        - (f1.flight_date + f1.departure_time)
                    )) / 60
                    + CASE
                        WHEN f2.arrival_time < f1.departure_time
                        THEN 1440
                        ELSE 0
                      END
                ) AS total_duration_minutes

            FROM available_flights f1

            JOIN available_flights f2
                ON f1.arrival_airport = f2.departure_airport
                AND f1.flight_date = f2.flight_date
                AND f2.departure_time > f1.arrival_time
                AND f1.class = f2.class

            WHERE f1.departure_airport = %s
              AND f2.arrival_airport = %s
              AND f1.flight_date = %s
              AND f1.seats_available > 0
              AND f2.seats_available > 0
        )

        SELECT *
        FROM connections
        WHERE (%s IS NULL OR total_price <= %s)
          AND (%s IS NULL OR
               total_duration_minutes <= %s * 60)
        ORDER BY {order_column};
    """

    return run_query(
        query,
        (
            departure_airport.upper(),
            destination_airport.upper(),
            flight_date,
            max_price,
            max_price,
            max_duration_hours,
            max_duration_hours
        )
    )


def get_flight_details(airline_code, flight_number, flight_date):
    # Retrieve detailed information about one flight.

    query = """
        SELECT
            f.airline_code,
            a.airline_name,
            f.flight_number,
            f.flight_date,
            dep.airport_name AS departure_airport,
            dep.IATA_Code AS departure_code,
            arr.airport_name AS arrival_airport,
            arr.IATA_Code AS arrival_code,
            f.departure_time,
            f.arrival_time,
            fa.class,
            fa.price
        FROM flight f

        JOIN airline a
            ON f.airline_code = a.airline_code

        JOIN airport dep
            ON f.departure_airport = dep.IATA_Code

        JOIN airport arr
            ON f.arrival_airport = arr.IATA_Code

        JOIN fare fa
            ON f.airline_code = fa.airline_code
            AND f.flight_number = fa.flight_number
            AND f.flight_date = fa.flight_date

        WHERE f.airline_code = %s
          AND f.flight_number = %s
          AND f.flight_date = %s

        ORDER BY fa.class;
    """

    return run_query(
        query,
        (airline_code, flight_number, flight_date)
    )
