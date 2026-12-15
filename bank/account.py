"""Account class representing an individual bank account."""

class Account:
    def __init__(self, account_number: str, pin: str, balance: float = 0.0):
        self.account_number = account_number
        self.pin = pin
        self.balance = float(balance)

    def verify_pin(self, pin: str) -> bool:
        """Verify if the entered PIN matches the account PIN."""
        return self.pin == pin

    def deposit(self, amount: float) -> float:
        """Deposit an amount into the account."""
        if amount <= 0:
            raise ValueError("Deposit amount must be greater than zero.")
        self.balance += amount
        return self.balance

    def withdraw(self, amount: float) -> float:
        """Withdraw an amount from the account if sufficient funds exist."""
        if amount <= 0:
            raise ValueError("Withdrawal amount must be greater than zero.")
        if amount > self.balance:
            raise ValueError("Insufficient funds.")
        self.balance -= amount
        return self.balance

    def to_dict(self) -> dict:
        """Convert account object to dictionary for storage."""
        return {
            "account_number": self.account_number,
            "pin": self.pin,
            "balance": self.balance
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Account':
        """Create an Account object from a dictionary."""
        return cls(
            account_number=data["account_number"],
            pin=data["pin"],
            balance=data["balance"]
        )
