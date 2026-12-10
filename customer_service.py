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
            VALUES ((SELECT COALESCE(MAX(address_ID),0) + 1 FROM address), %s, %s, %s, %s, %s);
            """

    execute_query(query, (street, city, state, str(zipcode), country, email))

def delete_address(address_id, email):
    # delete an address. Postgress will raise integrity error if a credit card uses this address as a billing address

    query = """DELETE from address WHERE address_ID = %s AND email = %s;"""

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
    verify_query = """ SELECT 1 FROM address WHERE address_ID = %s AND email= %s"""
    addr_df = run_query(verify_query, (billing_address_id, email))

    if addr_df.empty:
        raise ValueError("Invalid Billing Address: Address does not exists or belong to the account")

    query = """INSERT INTO credit_card(card_no, cardholder_name, expiration_date, billing_address_ID, emailID)
               VALUES(%s, %s, %s, %s, %s); """

    execute_query(query, (card_no, cardholder_name, expiration_date, billing_address_id, email))


def update_credit_card(card_no, email, cardholder_name, expiration_date, billing_address_id): 
    # updates cardholder name, expiration date, or billing address for an existing card.

    # verify ownership of new billing address
    verify_query = "SELECT 1 FROM address WHERE address_ID = %s AND emailID = %s;"

    addr_df = run_query(verify_query, (billing_address_id, email))

    if addr_df.empty():
        raise ValueError("Invalid Billing Adress ID: Address does not exist or belong to your account.")

    query = """UPDATE credit card
            SET cardholder_name = %s, expiration_date = %s, billing_address_ID = %s
            WHERE card_no = %s and emailID = %s """

    execute_query(query, (cardholder_name, expiration_date, billing_address_id, card_no, email))


def delete_credit_card(card_no, email):

    # deletes a credit card belonging to the customer

    query ="""DELETE from credit_card WHERE card_no = %s AND emailID = %s; """
    execute_query(query, (card_no, email))

