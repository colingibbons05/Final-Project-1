from PyQt6.QtWidgets import *
from gui import *
from accounts import *
import csv
import os

class Logic(QWidget, Ui_BankingInformation):
    """
    Main application logic for the banking interface.

    Handles:
    - Loading and saving account data
    - User authentication
    - Processing transactions
    - Updating the GUI
    """

    def __init__(self) -> None:
        """Initialize the application window and connect UI events."""

        super().__init__()
        self.setupUi(self)

        self.file_name: str = os.path.join(os.path.dirname(__file__), 'accounts.csv')
        self.accounts: dict = self.load_accounts()   # dictionary {name: (pin,balance)}
        self.current_account = None

        # Connect buttons
        self.submit_button.clicked.connect(self.process_transaction)
        self.clear_button.clicked.connect(self.clear_information)
        self.find_account_button.clicked.connect(self.find_account)

        self.enable_transaction_buttons(False)


    # FILE HANDLING
    def load_accounts(self) -> dict:
        """
        Load account data from a CSV file.

        Returns:
            dict: A dictionary mapping account names to (PIN, balance).
        """

        accounts = {}

        if os.path.exists(self.file_name):
            with open(self.file_name, mode='r', newline='') as file:
                reader = csv.reader(file)
                for row in reader:
                    if len(row) == 3:
                        name, pin, balance = row
                        try:
                            accounts[name] = (pin, float(balance))
                        except ValueError:
                            pass

        return accounts

    def save_accounts(self) -> None:
        """
        Save all account data to the CSV file.
        """

        with open(self.file_name, mode='w', newline='') as file:
            writer = csv.writer(file)
            for name, (pin, balance) in self.accounts.items():
                writer.writerow([name, pin, balance])


    # UI LOGIC
    def find_account(self) -> None:
        """
        Search for an existing account using the entered name and PIN.

        If found, enables transaction controls.
        If not found, allows account creation.
        """

        name: str = self.account_holder_name.text().strip()
        pin: str = self.pin_number.text().strip()

        if not name or not pin:
            self.account_exist_label.setText("Enter account name and PIN")
            return

        if not self.is_valid_pin(pin):
            self.account_exist_label.setText("PIN must be exactly 4 digits")
            return

        if name in self.accounts:
            stored_pin, balance = self.accounts[name]

            if pin != stored_pin:
                self.account_exist_label.setText("Incorrect PIN")
                self.enable_transaction_buttons(False)
                return

            # Successful login
            self.current_account = Account(name, pin, balance)
            self.account_exist_label.setText("Account found")
            self.enable_transaction_buttons(True)

            # Lock inputs after login
            self.account_holder_name.setEnabled(False)
            self.pin_number.setEnabled(False)

        else:
            self.current_account = None
            self.account_exist_label.setText("Account not found.\nCreate new account.")
            self.enable_transaction_buttons(False)
            self.set_balance_button.setEnabled(True)
            self.submit_button.setEnabled(True)

    def is_valid_pin(self, pin: str) -> bool:
        """Check if PIN is exactly 4 digits"""

        return pin.isdigit() and len(pin) == 4

    def enable_transaction_buttons(self, enabled: bool) -> None:
        """
        Enable or disable transaction-related buttons.
        """

        self.deposit_button.setEnabled(enabled)
        self.withdraw_button.setEnabled(enabled)
        self.set_balance_button.setEnabled(enabled)
        self.submit_button.setEnabled(enabled)


    # TRANSACTIONS
    def process_transaction(self) -> None:
        """
        Process a transaction based on user input.

        Handles:
        - Account creation
        - Deposits
        - Withdrawals
        - Balance updates
        """

        name: str = self.account_holder_name.text().strip()
        pin: str = self.pin_number.text().strip()
        amount_text: str = self.amount.text().strip()

        if not name or not pin:
            self.account_exist_label.setText("Enter name and PIN")
            return

        if not self.is_valid_pin(pin):
            self.account_exist_label.setText("PIN must be exactly 4 digits")
            return

        try:
            amount: float = float(amount_text)
        except ValueError:
            self.account_exist_label.setText("Invalid amount")
            return

        transaction_successful: bool = False

        # CREATE ACCOUNT
        if self.current_account is None:
            if self.set_balance_button.isChecked():
                self.current_account = Account(name, pin)
                self.current_account.set_balance(amount)
                transaction_successful = True
            else:
                self.account_exist_label.setText("Use Set Balance to create account")
                return

        # EXISTING ACCOUNT
        else:
            if self.deposit_button.isChecked():
                transaction_successful = self.current_account.deposit(amount)

            elif self.withdraw_button.isChecked():
                transaction_successful = self.current_account.withdraw(amount)

            elif self.set_balance_button.isChecked():
                self.current_account.set_balance(amount)
                transaction_successful = True

        # SAVE
        if transaction_successful:
            self.accounts[name] = (pin, self.current_account.get_balance())
            self.save_accounts()

            self.account_holder_name.setEnabled(False)
            self.pin_number.setEnabled(False)

            self.account_information.setText(str(self.current_account))
            self.account_exist_label.setText("Transaction successful")
            self.stackedWidget.setCurrentIndex(1)
        else:
            self.account_exist_label.setText("Transaction failed")


    # CLEAR
    def clear_information(self) -> None:
        """
        Reset all input fields and UI elements to their default state.
        """

        self.account_holder_name.clear()
        self.pin_number.clear()
        self.amount.clear()
        self.account_information.setText("")
        self.account_exist_label.setText("")

        self.current_account = None

        self.deposit_button.setChecked(False)
        self.withdraw_button.setChecked(False)
        self.set_balance_button.setChecked(False)

        self.account_holder_name.setEnabled(True)
        self.pin_number.setEnabled(True)

        self.enable_transaction_buttons(False)
        self.stackedWidget.setCurrentIndex(0)