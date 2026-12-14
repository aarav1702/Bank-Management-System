import getpass
import mysql.connector


def connect_database():
    password = getpass.getpass("Enter MySQL root password: ")

    # First connect without database to create it if needed
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password=password
    )
    cursor = conn.cursor()

    # Create database if it doesn't exist
    cursor.execute("CREATE DATABASE IF NOT EXISTS bank_db")
    cursor.close()
    conn.close()

    # Now connect to the bank_db database using the entered password
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password=password,
        database="bank_db"
    )
    cursor = conn.cursor()

    # Create table if it doesn't exist
    create_table_query = """
    CREATE TABLE IF NOT EXISTS accounts (
        acc_no INT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        balance FLOAT DEFAULT 0,
        kyc_status VARCHAR(20) DEFAULT 'Pending',
        phone VARCHAR(10),
        address VARCHAR(200),
        acc_type VARCHAR(20) DEFAULT 'Savings'
    )
    """
    cursor.execute(create_table_query)
    conn.commit()
    cursor.close()

    print("\n Connected to database successfully!")
    return conn


# FUNCTION 1: REGISTER NEW BANK ACCOUNT

def register_account(conn):
    print("\n" + "="*50)
    print("REGISTER NEW BANK ACCOUNT")
    print("="*50)

    # Get account details from user
    acc_no = int(input("Enter Account Number: "))
    name = input("Enter Account Holder Name: ")
    balance = float(input("Enter Initial Deposit Amount: "))
    phone = input("Enter Phone Number: ")
    address = input("Enter Address: ")

    print("\nAccount Type Options:")
    print("1. Savings")
    print("2. Current")
    acc_type_choice = input("Choose Account Type (1/2): ")

    if acc_type_choice == "1":
        acc_type = "Savings"
    else:
        acc_type = "Current"

    # Insert into database
    cursor = conn.cursor()
    query = """
    INSERT INTO accounts (acc_no, name, balance, kyc_status, phone, address, acc_type)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    values = (acc_no, name, balance, "Pending", phone, address, acc_type)
    try:
        cursor.execute(query, values)
        conn.commit()
        print("\n Account registered successfully!")
        print(f"  Account Number: {acc_no}")
        print(f"  Account Holder: {name}")
        print(f"  Balance: Rs. {balance}")
    except mysql.connector.Error as err:
        print(f"\n✗ Error: {err}")
    finally:
        cursor.close()


# FUNCTION 2: DISPLAY ALL ACCOUNT DETAILS

def display_all_accounts(conn):
    print("\n" + "="*80)
    print("ALL ACCOUNT DETAILS")
    print("="*80)

    cursor = conn.cursor()
    query = "SELECT * FROM accounts"
    cursor.execute(query)
    records = cursor.fetchall()

    if len(records) == 0:
        print("\n  No accounts found in database!")
    else:
        print(f"\n{'Acc No':<10} {'Name':<20} {'Balance':<12} {'KYC':<12} {'Phone':<11} {'Type':<10}")
        print("-"*80)

        for row in records:
            print(f"{row[0]:<10} {row[1]:<20} Rs.{row[2]:<9} {row[3]:<12} {row[4]:<15} {row[6]:<10}")

        print("-"*80)
        print(f"Total Accounts: {len(records)}")

    cursor.close()


# FUNCTION 3: DISPLAY SINGLE ACCOUNT

def display_single_account(conn):
    print("\n" + "="*50)
    print("SEARCH ACCOUNT DETAILS")
    print("="*50)

    acc_no = int(input("Enter Account Number to search: "))

    cursor = conn.cursor()
    query = "SELECT * FROM accounts WHERE acc_no = %s"
    cursor.execute(query, (acc_no,))
    record = cursor.fetchone()

    if record == None:
        print(f"\n Account {acc_no} not found!")
    else:
        print("\n" + "-"*40)
        print("       ACCOUNT DETAILS")
        print("-"*40)
        print(f"  Account Number : {record[0]}")
        print(f"  Name           : {record[1]}")
        print(f"  Balance        : Rs. {record[2]}")
        print(f"  KYC Status     : {record[3]}")
        print(f"  Phone          : {record[4]}")
        print(f"  Address        : {record[5]}")
        print(f"  Account Type   : {record[6]}")
        print("-"*40)
    cursor.close()


# FUNCTION 4: DELETE ACCOUNT DETAILS (CLEAR DATA)

def delete_account_details(conn):
    print("\n" + "="*50)
    print("DELETE ACCOUNT DETAILS")
    print("="*50)

    acc_no = int(input("Enter Account Number: "))

    # First, check if account exists
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM accounts WHERE acc_no = %s", (acc_no,))
    record = cursor.fetchone()

    if record == None:
        print(f"\n Account {acc_no} not found!")
    else:
        confirm = input(f"Are you sure you want to clear details of {record[1]}? (y/n): ")

        if confirm.lower() == 'y':
            query = """
            UPDATE accounts 
            SET phone = '', address = '', kyc_status = 'Pending'
            WHERE acc_no = %s
            """
            cursor.execute(query, (acc_no,))
            conn.commit()
            print("\n✓ Account details cleared successfully!")
        else:
            print("\n✗ Operation cancelled.")

    cursor.close()


# FUNCTION 5: DELETE AN ACCOUNT (COMPLETELY)

def delete_account(conn):
    print("\n" + "="*50)
    print("DELETE ACCOUNT")
    print("="*50)

    acc_no = int(input("Enter Account Number to delete: "))

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM accounts WHERE acc_no = %s", (acc_no,))
    record = cursor.fetchone()

    if record == None:
        print(f"\n Account {acc_no} not found!")
    else:
        print(f"\nAccount Holder: {record[1]}")
        print(f"Balance: Rs. {record[2]}")
        confirm = input("Are you sure you want to DELETE this account? (y/n): ")

        if confirm.lower() == 'y':
            query = "DELETE FROM accounts WHERE acc_no = %s"
            cursor.execute(query, (acc_no,))
            conn.commit()
            print("\n Account deleted successfully!")
        else:
            print("\n Deletion cancelled.")

    cursor.close()


# FUNCTION 6: MODIFY AN ACCOUNT

def modify_account(conn):
    print("\n" + "="*50)
    print("MODIFY ACCOUNT")
    print("="*50)

    acc_no = int(input("Enter Account Number to modify: "))

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM accounts WHERE acc_no = %s", (acc_no,))
    record = cursor.fetchone()

    if record == None:
        print(f"\n Account {acc_no} not found!")
    else:
        print(f"\nCurrent Details:")
        print(f"  Name: {record[1]}")
        print(f"  Phone: {record[4]}")
        print(f"  Address: {record[5]}")

        print("\nEnter new details (press Enter to keep current):")

        new_name = input(f"New Name [{record[1]}]: ")
        new_phone = input(f"New Phone [{record[4]}]: ")
        new_address = input(f"New Address [{record[5]}]: ")

        # Keep old value if user just presses Enter
        if new_name == "":
            new_name = record[1]
        if new_phone == "":
            new_phone = record[4]
        if new_address == "":
            new_address = record[5]

        query = """
        UPDATE accounts 
        SET name = %s, phone = %s, address = %s
        WHERE acc_no = %s
        """
        cursor.execute(query, (new_name, new_phone, new_address, acc_no))
        conn.commit()
        print("\n✓ Account modified successfully!")

    cursor.close()


# FUNCTION 7: DEPOSIT MONEY

def deposit_money(conn):
    print("\n" + "="*50)
    print("DEPOSIT MONEY")
    print("="*50)

    acc_no = int(input("Enter Account Number: "))

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM accounts WHERE acc_no = %s", (acc_no,))
    record = cursor.fetchone()

    if record == None:
        print(f"\n Account {acc_no} not found!")
    else:
        print(f"\nAccount Holder: {record[1]}")
        print(f"Current Balance: Rs. {record[2]}")

        amount = float(input("\nEnter amount to deposit: Rs. "))

        if amount <= 0:
            print("\n✗ Invalid amount! Amount must be greater than 0.")
        else:
            new_balance = record[2] + amount
            query = "UPDATE accounts SET balance = %s WHERE acc_no = %s"
            cursor.execute(query, (new_balance, acc_no))
            conn.commit()

            print("\n" + "-"*40)
            print("DEPOSIT SUCCESSFUL")
            print("-"*40)
            print(f"  Deposited    : Rs. {amount}")
            print(f"  New Balance  : Rs. {new_balance}")
            print("-"*40)

    cursor.close()


# FUNCTION 8: WITHDRAW MONEY

def withdraw_money(conn):
    print("\n" + "="*50)
    print("WITHDRAW MONEY")
    print("="*50)

    acc_no = int(input("Enter Account Number: "))

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM accounts WHERE acc_no = %s", (acc_no,))
    record = cursor.fetchone()

    if record == None:
        print(f"\n Account {acc_no} not found!")
    else:
        print(f"\nAccount Holder: {record[1]}")
        print(f"Current Balance: Rs. {record[2]}")

        amount = float(input("\nEnter amount to withdraw: Rs. "))

        if amount <= 0:
            print("\n✗ Invalid amount! Amount must be greater than 0.")
        elif amount > record[2]:
            print("\n✗ Insufficient balance!")
            print(f"  Available Balance: Rs. {record[2]}")
        else:
            new_balance = record[2] - amount
            query = "UPDATE accounts SET balance = %s WHERE acc_no = %s"
            cursor.execute(query, (new_balance, acc_no))
            conn.commit()

            print("\n" + "-"*40)
            print("WITHDRAWAL SUCCESSFUL")
            print("-"*40)
            print(f"  Withdrawn    : Rs. {amount}")
            print(f"  New Balance  : Rs. {new_balance}")
            print("-"*40)

    cursor.close()


# FUNCTION 9: UPDATE KYC DETAILS

def update_kyc(conn):
    print("\n" + "="*50)
    print("UPDATE KYC STATUS")
    print("="*50)

    acc_no = int(input("Enter Account Number: "))

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM accounts WHERE acc_no = %s", (acc_no,))
    record = cursor.fetchone()

    if record == None:
        print(f"\n Account {acc_no} not found!")
    else:
        print(f"\nAccount Holder: {record[1]}")
        print(f"Current KYC Status: {record[3]}")

        print("\nKYC Status Options:")
        print("1. Pending")
        print("2. Verified")
        print("3. Rejected")

        choice = input("\nSelect new KYC status (1/2/3): ")

        if choice == "1":
            new_status = "Pending"
        elif choice == "2":
            new_status = "Verified"
        elif choice == "3":
            new_status = "Rejected"
        else:
            print("\n✗ Invalid choice!")
            cursor.close()
            return

        query = "UPDATE accounts SET kyc_status = %s WHERE acc_no = %s"
        cursor.execute(query, (new_status, acc_no))
        conn.commit()

        print(f"\n✓ KYC Status updated to '{new_status}'!")

    cursor.close()


# FUNCTION: DISPLAY MAIN MENU

def display_menu():
    """
    Displays the main menu options
    """
    width = 50
    print("\n")
    print("╔" + "=" * width + "╗")
    print("║" + "BANK MANAGEMENT SYSTEM".center(width) + "║")
    print("║" + "Class 12 CBSE Project".center(width) + "║")
    print("║" + "By: Aarav Srivastava".center(width) + "║")
    print("╠" + "=" * width + "╣")
    print("║" + "1 → Register new bank account".ljust(width) + "║")
    print("║" + "2 → Display all account details".ljust(width) + "║")
    print("║" + "3 → Display a single account".ljust(width) + "║")
    print("║" + "4 → Delete account details".ljust(width) + "║")
    print("║" + "5 → Delete an account".ljust(width) + "║")
    print("║" + "6 → Modify an account".ljust(width) + "║")
    print("║" + "7 → Deposit money".ljust(width) + "║")
    print("║" + "8 → Withdraw money".ljust(width) + "║")
    print("║" + "9 → Update KYC details".ljust(width) + "║")
    print("║" + "0 → Exit".ljust(width) + "║")
    print("╚" + "=" * width + "╝")


# MAIN PROGRAM
def main():
    """
    Main function - Entry point of the program
    Contains the main menu loop
    """
    print("\n")
    print("*"*60)
    print("*                                                          *")
    print("*          WELCOME TO BANK MANAGEMENT SYSTEM               *")
    print("*                                                          *")
    print("*"*60)

    try:
        conn = connect_database()
    except mysql.connector.Error as err:
        print(f"\n Database Connection Error: {err}")
        print("Please check your MySQL server and credentials.")
        return

    # Main menu loop
    while True:
        display_menu()
        choice = input("\nEnter your choice (0-9): ")

        if choice == "1":
            register_account(conn)

        elif choice == "2":
            display_all_accounts(conn)

        elif choice == "3":
            display_single_account(conn)

        elif choice == "4":
            delete_account_details(conn)

        elif choice == "5":
            delete_account(conn)

        elif choice == "6":
            modify_account(conn)

        elif choice == "7":
            deposit_money(conn)

        elif choice == "8":
            withdraw_money(conn)

        elif choice == "9":
            update_kyc(conn)

        elif choice == "0":
            print("\n" + "="*50)
            print(" Thank you for using Bank Management System!")
            print("Goodbye!")
            print("="*50 + "\n")
            conn.close()
            break

        else:
            print("\n Invalid choice! Please enter a number between 0-9.")

        input("\nPress Enter to continue...")

main()