##Function: run_cli
##command line interface: view records, add records, update, delete, exit application
def run_cli():
    while True:
        print("\n=== Main Menu ===")
        print("1. View Records")
        print("2. Add a record")
        print("3. Update a record")
        print("4. Delete a record")
        print("5. Quit application")

        option = input("What do you wish to do? (1-5)\n").strip()

        ##user selects the retrive records option
        if option =="1":
            print("Retrieving records")
            ##TODO:retrive records from SQL database

        ##user selects the add a new record option
        elif option == "2":
            name = input("Enter name:").strip()
            age = input("Enter age: ").strip()
            print(f"Added {name} (Age: {age})")
            ##TODO: insert into the database and add all necessary attributes

        #user selects the  update record 
        elif option == "3":
            record_id = input("Enter the id of the record to update: ").strip
            print(f"Updating record: {record_id}")
            ##TODO: update record 
       ##user selects to delete a record
        elif option == "4":
            record_id = input("Enter the id of the record to delete").strip
            print(f"Deleting record with id: {record_id}")
            #TODO: implement record deletion
        ##user selects to exit the application, immediately stops execution 
        elif option == "5":
            print("Thank you for using our booking system. Exiting application")
            break
         ##ccatch case: typo, invalid option
        else:
            print ("Unknown command. Please try again.")





if __name__ == "__main__":
    run_cli()
