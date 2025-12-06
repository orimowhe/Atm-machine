import json
import os
import time
from datetime import datetime

DATA_FILE = "accounts.json"


def load_accounts():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}


def save_accounts(accounts):
    with open(DATA_FILE, "w") as f:
        json.dump(accounts, f, indent=4)


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def record_transaction(account, txn_type, amount, note=""):
    if "history" not in account:
        account["history"] = []
    account["history"].append({
        "time": now(),
        "type": txn_type,
        "amount": amount,
        "note": note
    })


def create_account():
    print("\n=== CREATE NEW ACCOUNT ===")
    username = input("Enter username: ").strip()
    pin = input("Set a 4-digit PIN: ").strip()

    if len(pin) != 4 or not pin.isdigit():
        print("❌ PIN must be 4 digits.")
        return

    accounts = load_accounts()
    if username in accounts:
        print("❌ Username already exists.")
        return

    try:
        balance = float(input("Enter initial deposit (₦): "))
    except ValueError:
        print("❌ Invalid amount.")
        return

    accounts[username] = {
        "pin": pin,
        "balance": balance,
        "history": [
            {"time": now(), "type": "init", "amount": balance, "note": "Initial deposit"}
        ]
    }
    save_accounts(accounts)
    print(f"✅ Account created for {username} with ₦{balance:.2f}\n")


def login():
    print("\n=== LOGIN ===")
    username = input("Username: ").strip()
    pin = input("PIN: ").strip()

    accounts = load_accounts()
    if username in accounts and accounts[username]["pin"] == pin:
        print(f"✅ Welcome back, {username}!")
        atm_menu(username, accounts)
    else:
        print("❌ Invalid username or PIN.\n")


def deposit(username, accounts):
    try:
        amt = float(input("Enter amount to deposit (₦): "))
        if amt <= 0:
            print("❌ Invalid amount.")
            return
    except ValueError:
        print("❌ Enter a valid number.")
        return

    accounts[username]["balance"] += amt
    record_transaction(accounts[username], "deposit", amt, "Cash deposit")
    save_accounts(accounts)
    print(f"💰 Deposited ₦{amt:.2f}. New balance: ₦{accounts[username]['balance']:.2f}\n")


def withdraw(username, accounts):
    try:
        amt = float(input("Enter amount to withdraw (₦): "))
        if amt <= 0:
            print("❌ Invalid amount.")
            return
    except ValueError:
        print("❌ Enter a valid number.")
        return

    if amt > accounts[username]["balance"]:
        print("❌ Insufficient funds.")
        return

    accounts[username]["balance"] -= amt
    record_transaction(accounts[username], "withdraw", -amt, "ATM withdrawal")
    save_accounts(accounts)
    print(f"💸 Withdrawn ₦{amt:.2f}. Remaining balance: ₦{accounts[username]['balance']:.2f}\n")


def check_balance(username, accounts):
    bal = accounts[username]["balance"]
    print(f"🏦 Current balance: ₦{bal:.2f}\n")


def transfer(username, accounts):
    to_user = input("Enter recipient username: ").strip()
    if to_user not in accounts:
        print("❌ Recipient not found.")
        return
    if to_user == username:
        print("❌ You cannot transfer to yourself.")
        return

    try:
        amt = float(input("Enter transfer amount (₦): "))
        if amt <= 0:
            print("❌ Invalid amount.")
            return
    except ValueError:
        print("❌ Enter a valid number.")
        return

    if amt > accounts[username]["balance"]:
        print("❌ Insufficient funds.")
        return

    accounts[username]["balance"] -= amt
    accounts[to_user]["balance"] += amt
    record_transaction(accounts[username], "transfer_out", -amt, f"To {to_user}")
    record_transaction(accounts[to_user], "transfer_in", amt, f"From {username}")
    save_accounts(accounts)
    print(f"✅ Transferred ₦{amt:.2f} to {to_user}. New balance: ₦{accounts[username]['balance']:.2f}\n")


def view_history(username, accounts):
    print("\n=== TRANSACTION HISTORY ===")
    history = accounts[username].get("history", [])
    if not history:
        print("No transactions yet.\n")
        return
    for tx in history:
        print(f"{tx['time']} | {tx['type']:12} | ₦{tx['amount']:.2f} | {tx['note']}")
    print()


def atm_menu(username, accounts):
    while True:
        print(f"\n=== ATM MENU ({username}) ===")
        print("1. Deposit")
        print("2. Withdraw")
        print("3. Check Balance")
        print("4. Transfer Funds")
        print("5. Transaction History")
        print("6. Logout")

        choice = input("Select an option (1-6): ").strip()

        if choice == "1":
            deposit(username, accounts)
        elif choice == "2":
            withdraw(username, accounts)
        elif choice == "3":
            check_balance(username, accounts)
        elif choice == "4":
            transfer(username, accounts)
        elif choice == "5":
            view_history(username, accounts)
        elif choice == "6":
            print("👋 Logging out...")
            time.sleep(1)
            break
        else:
            print("❌ Invalid option. Try again.\n")


def main():
    while True:
        print("\n===== 🏧 WELCOME TO UBA BANK ATM =====")
        print("1. Create Account")
        print("2. Login")
        print("3. Exit")

        choice = input("Select an option (1-3): ").strip()

        if choice == "1":
            create_account()
        elif choice == "2":
            login()
        elif choice == "3":
            print("👋 Thank you for using UBA BANK ATM. Goodbye!")
            break
        else:
            print("❌ Invalid choice. Try again.\n")


if __name__ == "__main__":
    main()
