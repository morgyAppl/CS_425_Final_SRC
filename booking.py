from datetime import date
from db import get_connection, run_query, execute_query

# BOOKING FLIGHTS

def create_booking(email, card_no, selected_flights, seat_class):
    """creates a booking for a connection (1 or more flight legs) inside
    a single transaction.
    Parameters:
    -email(str): Logged-in customer's emailID
    -card_no(str): Chosen credit card number
    -selected_flights (list of dicts): Each dict must have:
       {'airline_code': 'UAL', 'fligh_number': 'UA100', 'flight_date': '2026-12-01'}
    - seat_class (str):'Economy' or 'first' """

    if seat_class not in ('Economy', 'First'):
        raise ValueError("Seat class must be 'Economy' or 'First'.")

    if not selected_flights:
        raise ValueError("No flights selected for booking.")

    conn = None
    curr = None

    try:
        conn= get_connection()
        cur = conn.cursor()

        # 1. Verify the credit card belongs to the logged-in user

        cur.execute("SELECT 1 FROM credit_card WHERE card_no = %s AND emailID = %s;",(card_no, email))

        if cur.fetchone() is None:
            raise ValueError("Selected credit card does not belong to your account.")

        #2. Check seat availability for EVERY leg in the connection before booking
        cap_column = "eco_capacity" if seat_class == "Economy" else "first_capacity"

        for leg in selected_flights:
            airline = leg['airline_code']
            f_num = leg['flight_number']
            f_date = leg['flight_date']

            # lock the flight row briefly (FOR UPDATE) to prevent overbooking

            cur.execute(f"""SELECT {cap_column} 
                            FROM flight
                            WHERE airline_code = %s AND flight_number = %s AND flight_date = %s
                            FOR UPDATE;""", (airline, f_num, f_date))
            row = cur.fetchone()

            if row is None:
                raise ValueError(f"Flight {airline} {f_num} on {f_date} does not exist.")

            max_capacity = row[0]

            # Count active booked seats for this flight and class

            cur.execute("""SELECT COUNT(*)
                           FROM booking_contains_flights bcf
                           JOIN booking b on bcf.booking_id = b.booking_id   
                           WHERE bcf.airline_code = %s
                            AND  bcf.flight_number = %s
                            AND  bcf.flight_date = %s
                            AND  bcf.class = %s
                            AND  bcf.booking_status != 'Cancelled';""", (airline, f_num, f_date, seat_class))

            booked_seats = cur.fetchone

            if booked_seats >= max_capacity:
                raise ValueError(f"Flight {airline} {f_num} on {f_date} is sold out in {seat_class} class")  

        # 3. Generate the next booking_id
        cur.execute("SELECT COALESCE(MAX(booking_id), 100) + 1 FROM booking;") 
        new_booking_id = cur.fetchone()[0] 

        #4. Insert the main booking record
        cur.execute("""INSERT INTO booking (booking_id, booking_date, booking_status, emailID)
                    VALUES (%s, %s, %s, %s):""", (new_booking_id, date.today(), 'Confirmed', email))  

        #5. Insert each of flight leg into booking_contains_flight
        for leg in selected_flights:
            cur.execute("""INSERT INTO booking_contains_flight(booking_id, airline_code, flight_number, flight_date, card_no, class)
                            VALUES (%s, %s, %s, %s, %s, %s);""", (new_booking_id, leg['airline_code'], leg['flight_number'], leg['flight_date'], card_no, seat_class))
            

        conn.commit()
        return new_booking_id

    except Exception as e:
        if conn:
            conn.rollback()
        raise e

    finally:
        if cur: 
            cur.close()
        if conn:
            conn.close()    


# Browse and Cance bookings
def get_customer_bookings(email):
    """Retrieves all bookings and their flight leg details for the logged_in customer """

    query = """SELECT
                  b.booking_id,
                  b.booking_date,
                  b.booking_status,
                  bcf.airline_code,
                  bcf.flight_number,
                  bcf.flight date,
                  f.departure_airport,
                  f.arrival_airport,
                  f.departure_time,
                  f.arrival_time,
                  bcf.class,
                  fr.price,
                  bcf.card_no
               FROM booking b
               JOIN booking_contains_flight bcf ON b.booking_id = bcf.booking_id
               JOIN flight f ON bcf.airline_code = f.airline_code
                             AND bcf.flight_number = f.flight_number
                             AND bcf.flight_date = f.flight_date
                LEFT JOIN fare fr ON bcf.airline_code = fr.airline_code
                                     AND bcf.flight_number = fr.flight_number
                                     AND bcf.class = fr.class

                WHERE b.emailID = %s
                ORDER BY b.booking_id DESC, bcf.flight_date, f.departure_time;"""  
    return run_query(query, (email,))


def cancel_booking(booking_id, email):
    """cancels a booking belonging to the customer and releases the booked seats
     because booking_contains_flight has on Delete cascade on booking_id,
      deleting the booking row automatically removes its flight legs and frees the seats """

    query = "DELETE FROM booking WHERE booking_id = %s AND emailID = %s;"
    rows_deleted= execute_query(query, (booking_id, email))

    if rows_deleted == 0:
        return False, f"Booking #{booking_id} was not found under your account."
    return True, f"Booking #{booking_id} has been cancelled and your seats have been released."