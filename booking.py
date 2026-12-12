from datetime import date
from db import get_connection, run_query


def create_booking(email, card_no, selected_flights, seat_class):
    """
    selected_flights must be a list of dictionaries, for example:

    [
        {
            "airline_code": "UAL",
            "flight_number": "UA100",
            "flight_date": "2026-12-01"
        }
    ]

    For a connection, include both flights in the list.
    """

    if seat_class not in ("Economy", "First"):
        raise ValueError("Seat class must be Economy or First.")

    if not selected_flights:
        raise ValueError("Select at least one flight.")

    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        # Verify that the payment card belongs to this customer.
        cur.execute(
            """
            SELECT 1
            FROM credit_card
            WHERE card_no = %s AND emailID = %s;
            """,
            (card_no, email)
        )

        if cur.fetchone() is None:
            raise ValueError(
                "The selected card does not belong to this customer."
            )

        # Lock flights in a consistent order to reduce deadlocks.
        flights_to_check = sorted(
            selected_flights,
            key=lambda item: (
                item["airline_code"],
                item["flight_number"],
                str(item["flight_date"])
            )
        )

        for flight in flights_to_check:

            # Lock the flight row while checking its capacity.
            cur.execute(
                """
                SELECT first_capacity, eco_capacity
                FROM flight
                WHERE airline_code = %s
                  AND flight_number = %s
                  AND flight_date = %s
                FOR UPDATE;
                """,
                (
                    flight["airline_code"],
                    flight["flight_number"],
                    flight["flight_date"]
                )
            )

            capacity_row = cur.fetchone()

            if capacity_row is None:
                raise ValueError(
                    f"Flight not found: {flight['flight_number']}"
                )

            capacity = (
                capacity_row[0]
                if seat_class == "First"
                else capacity_row[1]
            )

            if capacity is None:
                raise ValueError("Flight capacity is not configured.")

            # Confirm that this flight offers the selected class.
            cur.execute(
                """
                SELECT 1
                FROM fare
                WHERE airline_code = %s
                  AND flight_number = %s
                  AND flight_date = %s
                  AND class = %s;
                """,
                (
                    flight["airline_code"],
                    flight["flight_number"],
                    flight["flight_date"],
                    seat_class
                )
            )

            if cur.fetchone() is None:
                raise ValueError(
                    f"{seat_class} fare is not offered "
                    f"for {flight['flight_number']}."
                )

            # Count seats already booked, excluding cancelled bookings.
            cur.execute(
                """
                SELECT COUNT(*)
                FROM booking_contains_flight bcf
                JOIN booking b
                    ON b.booking_id = bcf.booking_id
                WHERE bcf.airline_code = %s
                  AND bcf.flight_number = %s
                  AND bcf.flight_date = %s
                  AND bcf.class = %s
                  AND b.booking_status <> 'Cancelled';
                """,
                (
                    flight["airline_code"],
                    flight["flight_number"],
                    flight["flight_date"],
                    seat_class
                )
            )

            booked_seats = cur.fetchone()[0]

            if booked_seats >= capacity:
                raise ValueError(
                    f"No {seat_class} seats remain on "
                    f"{flight['flight_number']}."
                )

        # Generate the next booking ID safely for this project.
        cur.execute("LOCK TABLE booking IN EXCLUSIVE MODE;")

        cur.execute(
            """
            SELECT COALESCE(MAX(booking_id), 100) + 1
            FROM booking;
            """
        )

        booking_id = cur.fetchone()[0]

        # Create the booking record.
        cur.execute(
            """
            INSERT INTO booking
            (booking_id, booking_date, booking_status, emailID)
            VALUES (%s, %s, 'Confirmed', %s);
            """,
            (booking_id, date.today(), email)
        )

        # Add each flight leg to the booking.
        for flight in selected_flights:

            cur.execute(
                """
                INSERT INTO booking_contains_flight
                (booking_id, airline_code, flight_number,
                 flight_date, card_no, class)
                VALUES (%s, %s, %s, %s, %s, %s);
                """,
                (
                    booking_id,
                    flight["airline_code"],
                    flight["flight_number"],
                    flight["flight_date"],
                    card_no,
                    seat_class
                )
            )

        conn.commit()

        return booking_id

    except Exception:
        if conn is not None:
            conn.rollback()

        raise

    finally:
        if cur is not None:
            cur.close()

        if conn is not None:
            conn.close()


def get_customer_bookings(email):

    query = """
        SELECT
            b.booking_id,
            b.booking_date,
            b.booking_status,

            f.airline_code,
            f.flight_number,
            f.flight_date,

            f.departure_airport,
            f.arrival_airport,

            f.departure_time,
            f.arrival_time,

            bcf.class,
            fa.price,
            bcf.card_no

        FROM booking b

        JOIN booking_contains_flight bcf
            ON bcf.booking_id = b.booking_id

        JOIN flight f
            ON f.airline_code = bcf.airline_code
            AND f.flight_number = bcf.flight_number
            AND f.flight_date = bcf.flight_date

        LEFT JOIN fare fa
            ON fa.airline_code = bcf.airline_code
            AND fa.flight_number = bcf.flight_number
            AND fa.flight_date = bcf.flight_date
            AND fa.class = bcf.class

        WHERE b.emailID = %s

        ORDER BY
            b.booking_id DESC,
            f.flight_date,
            f.departure_time;
    """

    return run_query(query, (email,))


def cancel_booking(booking_id, email):

    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            """
            UPDATE booking
            SET booking_status = 'Cancelled'
            WHERE booking_id = %s
              AND emailID = %s
              AND booking_status <> 'Cancelled';
            """,
            (booking_id, email)
        )

        if cur.rowcount == 0:
            raise ValueError(
                "Booking not found, does not belong to this customer, "
                "or has already been cancelled."
            )

        conn.commit()

        return True

    except Exception:
        if conn is not None:
            conn.rollback()

        raise

    finally:
        if cur is not None:
            cur.close()

        if conn is not None:
            conn.close()
