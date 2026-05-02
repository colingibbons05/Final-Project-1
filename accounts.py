account_credentials = []

class Account:
    """
    Respresents a basic bank account
    Stores account holder information, PIN, and balance,
    and provides methods for deposits and withdrawals.
    """

    def __init__(self, name: str, pin:str, balance: float=0.0) -> None:
        self.__account_name: str = name
        self.__pin: str = pin
        self.__account_balance: float = balance

        self.set_balance(balance)

        # Store credentials if not already saved
        if [name, pin] not in account_credentials:
            account_credentials.append([name, pin])

    def deposit(self, amount: float) -> bool:
        """Deposit money into account"""

        if not isinstance(amount, (int,float)):
            raise TypeError('Amount must be a number')

        if amount > 0:
            self.__account_balance += amount
            return True
        return False

    def withdraw(self, amount: float) -> bool:
        """Withdraw money from account"""

        if not isinstance(amount, (int,float)):
            raise TypeError('Amount must be a number')

        if 0 < amount <= self.__account_balance:
            self.__account_balance -= amount
            return True

        return False

    def get_balance(self) -> float:
        """Returns balance of account"""

        return self.__account_balance

    def get_name(self) -> str:
        """Returns account holder name"""

        return self.__account_name

    def get_pin(self) -> str:
        """Returns account PIN"""

        return self.__pin

    def set_balance(self, value: float) -> None:
        """Set account balance"""

        if value < 0:
            self.__account_balance = 0.0
        else:
            self.__account_balance = value

    def set_name(self, value: str) -> None:
        self.__account_name = value

    def __str__(self) -> str:
        return (f'Account name = {self.get_name()}\n'
                f'Account balance = {self.get_balance():.2f}')

class SavingAccount(Account):
    """
    Represents a savings account with:
    - Minimum balance requirement
    - Interest applied every 5 deposits
    """

    MINIMUM: float = 100
    RATE: float = 0.02

    def __init__(self, name: str, pin: str) -> None:
        super().__init__(name, pin, self.MINIMUM)
        self.__deposit_count: int = 0

    def apply_interest(self) -> None:
        """Apply interest every 5 deposits"""

        if self.__deposit_count > 0 and self.__deposit_count % 5 == 0:
            interest = self.get_balance() * self.RATE
            super().deposit(interest)

    def deposit(self, amount: float) -> bool:
        """Deposit and track count"""

        if super().deposit(amount):
            self.__deposit_count += 1
            self.apply_interest()
            return True
        return False

    def withdraw(self, amount: float) -> bool:
        """Withdraw while maintaining minimum"""

        if amount > 0 and (self.get_balance() - amount) >= self.MINIMUM:
            return super().withdraw(amount)
        return False

    def set_balance(self, value: float) -> None:
        if value < self.MINIMUM:
            super().set_balance(self.MINIMUM)
        else:
            super().set_balance(value)

    def __str__(self):
        return f'SAVING ACCOUNT: {super().__str__()}'