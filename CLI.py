
from db import run_query

from customer_service import (
    check_customer_exists,
    check_airport_exists,
    register_customer,
    get_customer_addressess,
    add_address,
    delete_address,
    update_address,
    add_credit_card,
    get_customer_cards,
    update_credit_card,
    delete_credit_card,
    search_direct_flights,
    search_one_stop_connections,
    get_flight_details
)

from booking import (
    create_booking,
    get_customer_bookings,
    cancel_booking
)


def show_df(df):
    if df is None or df.empty:
        print("No records found.")
    else:
        print(df.to_string(index=False))


# 1. Customer registration

def register():

    print("\n=== Create Customer Account ===")

    email = input("Email: ").strip()

    if not check_customer_exists(email).empty:
        print("An account with that email already exists.")
        return None

    first_name = input("First name: ").strip()
    middle_name = input("Middle name (optional): ").strip()
    last_name = input("Last name: ").strip()

    home_airport = input(
        "Home airport IATA code (example: ORD): "
    ).strip().upper()

    if check_airport_exists(home_airport).empty:
        print("Airport code not found.")
        return None

    register_customer(
        email,
        first_name,
        middle_name,
        last_name,
        home_airport
    )

    print("Account created successfully.")

    return email


# 2. Address management

def manage_addresses(email):

    while True:

        print("\n=== Address Management ===")
        print("1. View addresses")
        print("2. Add address")
        print("3. Update address")
        print("4. Delete address")
        print("5. Back")

        choice = input("Choose an option: ").strip()

        if choice == "1":

            show_df(get_customer_addressess(email))

        elif choice == "2":

            street = input("Street: ")
            city = input("City: ")
            state = input("State: ")
            zipcode = input("ZIP/postal code: ")
            country = input("Country: ")

            add_address(
                email,
                street,
                city,
                state,
                zipcode,
                country
            )

            print("Address added successfully.")

        elif choice == "3":

            address_id = int(input("Address ID: "))

            street = input("Updated street: ")
            city = input("Updated city: ")
            state = input("Updated state: ")
            zipcode = input("Updated ZIP/postal code: ")
            country = input("Updated country: ")

            update_address(
                address_id,
                email,
                street,
                city,
                state,
                zipcode,
                country
            )

            print("Address updated successfully.")

        elif choice == "4":

            address_id = int(input("Address ID to delete: "))

            success, message = delete_address(
                address_id,
                email
            )

            print(message)

        elif choice == "5":

            return

        else:

            print("Invalid option.")


# 3. Credit card management

def manage_cards(email):

    while True:

        print("\n=== Credit Card Management ===")
        print("1. View cards")
        print("2. Add card")
        print("3. Update card")
        print("4. Delete card")
        print("5. Back")

        choice = input("Choose an option: ").strip()

        if choice == "1":

            show_df(get_customer_cards(email))

        elif choice == "2":

            card_no = input("Card number: ").strip()
            cardholder_name = input("Cardholder name: ").strip()
            expiration_date = input(
                "Expiration date (YYYY-MM-DD): "
            ).strip()

            billing_address_id = int(
                input("Billing address ID: ")
            )

            add_credit_card(
                card_no,
                cardholder_name,
                expiration_date,
                billing_address_id,
                email
            )

            print("Credit card added successfully.")

        elif choice == "3":

            card_no = input("Existing card number: ").strip()
            cardholder_name = input("Updated cardholder name: ").strip()

            expiration_date = input(
                "Updated expiration date (YYYY-MM-DD): "
            ).strip()

            billing_address_id = int(
                input("Updated billing address ID: ")
            )

            update_credit_card(
                card_no,
                email,
                cardholder_name,
                expiration_date,
                billing_address_id
            )

            print("Credit card updated successfully.")

        elif choice == "4":

            card_no = input("Card number to delete: ").strip()

            success, message = delete_credit_card(
                card_no,
                email
            )

            print(message)

        elif choice == "5":

            return

        else:

            print("Invalid option.")


# 4. Search and book flights

def search_and_book(email):

    departure = input(
        "Departure airport IATA code: "
    ).strip().upper()

    destination = input(
        "Destination airport IATA code: "
    ).strip().upper()

    flight_date = input(
        "Departure date (YYYY-MM-DD): "
    ).strip()

    print("\n1. Search direct flights")
    print("2. Search one-stop connections")

    search_type = input("Choose an option: ").strip()

    if search_type == "1":

        results = search_direct_flights(
            departure,
            destination,
            flight_date
        )

    elif search_type == "2":

        max_price_input = input(
            "Maximum total price (press Enter to skip): "
        ).strip()

        max_duration_input = input(
            "Maximum duration in hours (press Enter to skip): "
        ).strip()

        sort_by = input(
            "Sort by price or duration [price]: "
        ).strip().lower()

        if not sort_by:
            sort_by = "price"

        results = search_one_stop_connections(
            departure,
            destination,
            flight_date,
            float(max_price_input) if max_price_input else None,
            float(max_duration_input) if max_duration_input else None,
            sort_by
        )

    else:

        print("Invalid search option.")
        return

    show_df(results)

    if results.empty:
        return

    book_choice = input(
        "\nWould you like to book one of these options? (y/n): "
    ).strip().lower()

    if book_choice != "y":
        return

    cards = get_customer_cards(email)

    print("\nYour saved payment cards:")
    show_df(cards)

    if cards.empty:
        print("Please add a credit card before booking.")
        return

    card_no = input(
        "Enter the full card number to use: "
    ).strip()

    seat_class = input(
        "Seat class (Economy/First): "
    ).strip().title()

    row_number = int(
        input("Enter result row number (starting at 0): ")
    )

    if row_number < 0 or row_number >= len(results):
        print("Invalid result row number.")
        return

    selected_row = results.iloc[row_number]

    if search_type == "1":

        selected_flights = [
            {
                "airline_code": selected_row["airline_code"],
                "flight_number": selected_row["flight_number"],
                "flight_date": str(selected_row["flight_date"])
            }
        ]

    else:

        selected_flights = [
            {
                "airline_code": selected_row["airline1"],
                "flight_number": selected_row["flight1"],
                "flight_date": str(selected_row["date1"])
            },
            {
                "airline_code": selected_row["airline2"],
                "flight_number": selected_row["flight2"],
                "flight_date": str(selected_row["date2"])
            }
        ]

    booking_id = create_booking(
        email,
        card_no,
        selected_flights,
        seat_class
    )

    print("\nBooking confirmed!")
    print(f"Your booking ID is: {booking_id}")


# 5. Flight details

def flight_details_menu():

    airline_code = input("Airline code: ").strip().upper()
    flight_number = input("Flight number: ").strip()
    flight_date = input("Flight date (YYYY-MM-DD): ").strip()

    details = get_flight_details(
        airline_code,
        flight_number,
        flight_date
    )

    show_df(details)


# 6. Customer account menu

def account_menu(email):

    while True:

        print(f"\n=== Account Menu: {email} ===")
        print("1. View account information")
        print("2. Manage addresses")
        print("3. Manage credit cards")
        print("4. Search and book flights")
        print("5. View bookings")
        print("6. Cancel booking")
        print("7. View flight details")
        print("8. Log out")

        choice = input("Choose an option: ").strip()

        if choice == "1":

            show_df(check_customer_exists(email))

        elif choice == "2":

            manage_addresses(email)

        elif choice == "3":

            manage_cards(email)

        elif choice == "4":

            search_and_book(email)

        elif choice == "5":

            show_df(get_customer_bookings(email))

        elif choice == "6":

            bookings = get_customer_bookings(email)

            show_df(bookings)

            booking_id = int(
                input("Enter booking ID to cancel: ")
            )

            cancel_booking(booking_id, email)

            print("Booking cancelled successfully.")
            print("The seats have been released.")

        elif choice == "7":

            flight_details_menu()

        elif choice == "8":

            print("Logging out.")
            return

        else:

            print("Invalid option.")


# 7. Main application

def run_cli():

    while True:

        print("\n=== Airline Flight Booking System ===")
        print("1. Register")
        print("2. Log in")
        print("3. Exit")

        choice = input("Choose an option: ").strip()

        try:

            if choice == "1":

                email = register()

                if email:
                    account_menu(email)

            elif choice == "2":

                email = input("Enter your account email: ").strip()

                if check_customer_exists(email).empty:

                    print("Customer account not found.")

                else:

                    account_menu(email)

            elif choice == "3":

                print("Thank you for using the Airline Booking System.")
                break

            else:

                print("Invalid option.")

        except (ValueError, TypeError) as exc:

            print(f"Input error: {exc}")

        except Exception as exc:

            print(f"Operation failed: {exc}")


if __name__ == "__main__":
    run_cli()
