import psycopg2
from db import run_query, execute_query


# 1. Registration and customer information

def check_customer_exists(email):
    query = "SELECT * FROM customer WHERE emailID = %s;"
    return run_query(query, (email,))


def check_airport_exists(iata_code):
    query = "SELECT * FROM airport WHERE IATA_Code = %s;"
    return run_query(query, (iata_code.strip().upper(),))


def register_customer(email, first_name, middle_name, last_name, home_airport):
    middle = middle_name.strip() if middle_name and middle_name.strip() else None

    query = """
        INSERT INTO customer
        (emailID, first_name, middle_name, last_name, IATA_Code)
        VALUES (%s, %s, %s, %s, %s);
    """

    return execute_query(
        query,
        (
            email.strip(),
            first_name.strip(),
            middle,
            last_name.strip(),
            home_airport.strip().upper()
        )
    )


# 2. Address management

def get_customer_addressess(email):
    query = """
        SELECT address_ID, street, city, state, zipcode, country
        FROM address
        WHERE emailID = %s
        ORDER BY address_ID;
    """

    return run_query(query, (email,))


# Alias with corrected spelling
get_customer_addresses = get_customer_addressess


def add_address(email, street, city, state, zipcode, country):
    query = """
        INSERT INTO address
        (address_ID, street, city, state, zipcode, country, emailID)
        VALUES (
            (SELECT COALESCE(MAX(address_ID), 0) + 1 FROM address),
            %s, %s, %s, %s, %s, %s
        );
    """

    return execute_query(
        query,
        (street, city, state, str(zipcode), country, email)
    )


def delete_address(address_id, email):
    query = """
        DELETE FROM address
        WHERE address_ID = %s AND emailID = %s;
    """

    try:
        count = execute_query(query, (address_id, email))

        if count == 1:
            return True, "Address deleted successfully."

        return False, "Address not found."

    except psycopg2.IntegrityError:
        return False, (
            "This address is used as a billing address "
            "and cannot be deleted."
        )

    except Exception as exc:
        return False, f"Could not delete address: {exc}"


def update_address(address_id, email, street, city, state, zipcode, country):
    query = """
        UPDATE address
        SET street = %s,
            city = %s,
            state = %s,
            zipcode = %s,
            country = %s
        WHERE address_ID = %s AND emailID = %s;
    """

    count = execute_query(
        query,
        (street, city, state, str(zipcode), country, address_id, email)
    )

    if count == 0:
        raise ValueError("Address not found for this customer.")


# 3. Credit card management

def add_credit_card(card_no, cardholder_name, expiration_date,
                    billing_address_id, email):

    verify_query = """
        SELECT 1
        FROM address
        WHERE address_ID = %s AND emailID = %s;
    """

    address_df = run_query(
        verify_query,
        (billing_address_id, email)
    )

    if address_df.empty:
        raise ValueError(
            "Billing address does not belong to this customer."
        )

    query = """
        INSERT INTO credit_card
        (card_no, cardholder_name, expiration_date,
         billing_address_ID, emailID)
        VALUES (%s, %s, %s, %s, %s);
    """

    return execute_query(
        query,
        (
            card_no,
            cardholder_name,
            expiration_date,
            billing_address_id,
            email
        )
    )


def get_customer_cards(email):
    query = """
        SELECT card_no, cardholder_name,
               expiration_date, billing_address_ID
        FROM credit_card
        WHERE emailID = %s
        ORDER BY card_no;
    """

    return run_query(query, (email,))


def update_credit_card(card_no, email, cardholder_name,
                       expiration_date, billing_address_id):

    verify_query = """
        SELECT 1
        FROM address
        WHERE address_ID = %s AND emailID = %s;
    """

    address_df = run_query(
        verify_query,
        (billing_address_id, email)
    )

    if address_df.empty:
        raise ValueError(
            "Billing address does not belong to this customer."
        )

    query = """
        UPDATE credit_card
        SET cardholder_name = %s,
            expiration_date = %s,
            billing_address_ID = %s
        WHERE card_no = %s AND emailID = %s;
    """

    count = execute_query(
        query,
        (
            cardholder_name,
            expiration_date,
            billing_address_id,
            card_no,
            email
        )
    )

    if count == 0:
        raise ValueError("Credit card not found for this customer.")


def delete_credit_card(card_no, email):
    # Do not delete a card that is part of booking history.

    used_query = """
        SELECT 1
        FROM booking_contains_flight
        WHERE card_no = %s
        LIMIT 1;
    """

    used_df = run_query(used_query, (card_no,))

    if not used_df.empty:
        return False, (
            "This card is attached to booking history "
            "and cannot be deleted."
        )

    query = """
        DELETE FROM credit_card
        WHERE card_no = %s AND emailID = %s;
    """

    count = execute_query(query, (card_no, email))

    if count == 1:
        return True, "Credit card deleted successfully."

    return False, "Credit card not found."


# 4. Direct flight search

def search_direct_flights(departure_airport, arrival_airport, flight_date):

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
            fa.class,
            fa.price,

            CASE
                WHEN fa.class = 'First' THEN f.first_capacity
                ELSE f.eco_capacity
            END - COUNT(b.booking_id) AS seats_available

        FROM flight f

        JOIN airline a
            ON a.airline_code = f.airline_code

        JOIN airport dep
            ON dep.IATA_Code = f.departure_airport

        JOIN airport arr
            ON arr.IATA_Code = f.arrival_airport

        JOIN fare fa
            ON fa.airline_code = f.airline_code
            AND fa.flight_number = f.flight_number
            AND fa.flight_date = f.flight_date

        LEFT JOIN booking_contains_flight bcf
            ON bcf.airline_code = f.airline_code
            AND bcf.flight_number = f.flight_number
            AND bcf.flight_date = f.flight_date
            AND bcf.class = fa.class

        LEFT JOIN booking b
            ON b.booking_id = bcf.booking_id
            AND b.booking_status <> 'Cancelled'

        WHERE f.departure_airport = %s
          AND f.arrival_airport = %s
          AND f.flight_date = %s

        GROUP BY
            f.airline_code,
            a.airline_name,
            f.flight_number,
            f.flight_date,
            f.departure_airport,
            dep.airport_name,
            f.arrival_airport,
            arr.airport_name,
            f.departure_time,
            f.arrival_time,
            fa.class,
            fa.price,
            f.first_capacity,
            f.eco_capacity

        HAVING
            CASE
                WHEN fa.class = 'First' THEN f.first_capacity
                ELSE f.eco_capacity
            END - COUNT(b.booking_id) > 0

        ORDER BY fa.price;
    """

    return run_query(
        query,
        (
            departure_airport.strip().upper(),
            arrival_airport.strip().upper(),
            flight_date
        )
    )


# 5. One-stop connection search

def search_one_stop_connections(
        departure_airport,
        destination_airport,
        flight_date,
        max_price=None,
        max_duration_hours=None,
        sort_by="price"):

    if sort_by not in ("price", "duration"):
        raise ValueError("sort_by must be 'price' or 'duration'.")

    order_column = (
        "total_duration_minutes"
        if sort_by == "duration"
        else "total_price"
    )

    query = f"""
        WITH available AS (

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
                    WHEN fa.class = 'First' THEN f.first_capacity
                    ELSE f.eco_capacity
                END - COUNT(b.booking_id) AS seats_left,

                (f.flight_date + f.departure_time) AS depart_ts,

                (
                    f.flight_date + f.arrival_time
                    + CASE
                        WHEN f.arrival_time <= f.departure_time
                        THEN INTERVAL '1 day'
                        ELSE INTERVAL '0 day'
                      END
                ) AS arrive_ts

            FROM flight f

            JOIN fare fa
                ON fa.airline_code = f.airline_code
                AND fa.flight_number = f.flight_number
                AND fa.flight_date = f.flight_date

            LEFT JOIN booking_contains_flight bcf
                ON bcf.airline_code = f.airline_code
                AND bcf.flight_number = f.flight_number
                AND bcf.flight_date = f.flight_date
                AND bcf.class = fa.class

            LEFT JOIN booking b
                ON b.booking_id = bcf.booking_id
                AND b.booking_status <> 'Cancelled'

            GROUP BY
                f.airline_code,
                f.flight_number,
                f.flight_date,
                f.departure_airport,
                f.arrival_airport,
                f.departure_time,
                f.arrival_time,
                fa.class,
                fa.price,
                f.first_capacity,
                f.eco_capacity
        )

        SELECT
            x.airline_code AS airline1,
            x.flight_number AS flight1,
            x.flight_date AS date1,

            y.airline_code AS airline2,
            y.flight_number AS flight2,
            y.flight_date AS date2,

            x.departure_airport,
            y.arrival_airport,

            x.class,
            x.price + y.price AS total_price,

            EXTRACT(
                EPOCH FROM (y.arrive_ts - x.depart_ts)
            ) / 60 AS total_duration_minutes

        FROM available x

        JOIN available y
            ON y.departure_airport = x.arrival_airport
            AND y.class = x.class
            AND y.depart_ts >= x.arrive_ts + INTERVAL '30 minutes'

        WHERE x.departure_airport = %s
          AND y.arrival_airport = %s
          AND x.flight_date = %s
          AND x.seats_left > 0
          AND y.seats_left > 0

          AND (%s IS NULL OR x.price + y.price <= %s)

          AND (
              %s IS NULL
              OR EXTRACT(
                  EPOCH FROM (y.arrive_ts - x.depart_ts)
              ) / 3600 <= %s
          )

        ORDER BY {order_column};
    """

    return run_query(
        query,
        (
            departure_airport.strip().upper(),
            destination_airport.strip().upper(),
            flight_date,
            max_price,
            max_price,
            max_duration_hours,
            max_duration_hours
        )
    )


# 6. Flight details

def get_flight_details(airline_code, flight_number, flight_date):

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
            ON a.airline_code = f.airline_code

        JOIN airport dep
            ON dep.IATA_Code = f.departure_airport

        JOIN airport arr
            ON arr.IATA_Code = f.arrival_airport

        LEFT JOIN fare fa
            ON fa.airline_code = f.airline_code
            AND fa.flight_number = f.flight_number
            AND fa.flight_date = f.flight_date

        WHERE f.airline_code = %s
          AND f.flight_number = %s
          AND f.flight_date = %s

        ORDER BY fa.class;
    """

    return run_query(
        query,
        (
            airline_code.strip().upper(),
            flight_number,
            flight_date
        )
    )
