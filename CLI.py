from db import execute_query, run_query

##Function: add)passenger: add passenger to database from info given by user
def add_passenger(first_name, last_name, email):
    query = """
        INSERT INTO Passengers (first_name, last_name, email)
        VALUES (%s, %s, %s);
    """
    execute_query(query, (first_name, last_name, email))
    print("Passenger added Successfully")

##function: update_email: updates the passenger's email when given the passenger id and the new email
def update_email(passenger_id, new_email):
    query = """
        UPDATE Passengers
        SET email = %s
        WHERE passenger_id = %s;
    """
    execute_query(query, (new_email, passenger_id))
    print("Passenger email updated.")

##Function: delete passenger: deletes passenger when passenger id is passed through
def delete_passenger(passenger_id):
    query = """
        DELETE FROM Passengers
        WHERE passenger_id = %s;
    """
    execute_query(query, (passenger_id,))
    print("Passenger deleted.")

##Function: view_passengers: view all passengers in database
def view_passengers():
    df = run_query("SELECT * FROM Passengers;")
    print(df.to_string(index=False))


##Function: print_main_menu: prints the basic main menu for the application
def print_main_menu():
     print("\n=== Main Menu ===")
     print("1. View Passengers")
     print("2. Create an account")
     print("3. Update passenger info")
     print("4. Delete your account")
     print("5. Quit application")

##Function: Print account menu: prints the basic account menu
def print_account_menu():
     print("\n=== Account menu ===")
     print("1. Create a new booking?")##book a flight
     print("2. View account information")## print information on account: email, name, addr, etc
     print("3. Edit account info")
     print("4.Return to main menu")## go back to main loop


##Function: run_cli view records, add records, update, delete, exit application
##Command line interface main execution for UI the user will interact with
def run_cli():
    while True:
        print_main_menu()

        option = input("Select an option (1-5)\n").strip()

        ##user selects the retrive records option
        if option =="1":
            print("Retrieving records")
            ##TODO:retrive records from SQL database

        ##user selects the add a new account option
        elif option == "2":
            fname = input("Enter first name: ").strip()
            lname= input("Enter your last name:  ").strip()

            ##concat name into one full name: 
            full_name = fname + " " + lname

            email = input("Enter email: ").strip()##primary key
            address = input("Enter your street address: ")
            city = input("Enter your city: ")
            state = input("Enter your state/province: ")
            country = input("Enter your country: ")

            ##Concatinating the full address
            full_address = address + " " + city + ", " + state + ", " + country
            print(f"Full address: {full_address}")    ##debugging purposes

            ##Add a credit card and information
            print("Please add the card information associated with this account")
            card_no = input("Card number: ")
            card_name = input("Name associated with the card: ")

            add_passenger(fname, lname, email)
            print(f"Added {full_name} (email: {email})")
            ##TODO: insert into the database
            
            print_account_menu()
            choice = input("Select an option (1-3)\n")
            ##user has the choice to view account info, create new booking, edit account info, or return to main menu
            
            ## user chooses to create a new booking
            if choice == "1":
                ##TODO: create new booking
                pass
            ##user chooses to view account info
            elif choice == "2":
                print(f"Name: {name}, Email: {email}")
           
            ##user choices to update account info:
            elif choice == "3": 
                print(f"Current account info: Name: {name}, Email: {email}")
                selection = input ("Which entry do you wish to update? (1: name/2: email/ 3: Address)")

                if selection == "1":
                    name = input("New name:")

                elif selection == "2":
                    email = input("New email: ")

                elif selection == "3":
                     address = input("Enter your street address: ")
                     city = input("Enter your city: ")
                     state = input("Enter your state/province: ")
                     country = input("Enter your country: ")
                else:
                    print("Invalid entry, please try again")


        #user selects the  update record 
        elif option == "3":
            record_id = input("Enter the id of the record to update: ").strip()
            print(f"Updating record: {record_id}")
            ##TODO: update record 
       ##user selects to delete a record
        elif option == "4":
            record_id = input("Enter the id of the record to delete").strip()
            print(f"Deleting record with id: {record_id}")
            #TODO: implement record deletion
        ##user selects to exit the application, immediately stops execution 
        elif option == "5":
            print("Thank you for using our booking system. Exiting application")
            break
         ##ccatch case: typo, invalid option
        else:
            print("Unknown command. Please try again.")


if __name__ == "__main__":
    run_cli()
