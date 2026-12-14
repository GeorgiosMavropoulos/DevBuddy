import pytest
from bank.account import Account

def test_account_init():
    acc = Account("12345", "1111", 100.0)
    assert acc.account_number == "12345"
    assert acc.pin == "1111"
    assert acc.balance == 100.0

def test_verify_pin():
    acc = Account("12345", "1111", 100.0)
    assert acc.verify_pin("1111") is True
    assert acc.verify_pin("2222") is False

def test_deposit():
    acc = Account("12345", "1111", 50.0)
    new_bal = acc.deposit(25.0)
    assert new_bal == 75.0
    assert acc.balance == 75.0

def test_deposit_invalid():
    acc = Account("12345", "1111", 50.0)
    with pytest.raises(ValueError, match="Deposit amount must be greater than zero."):
        acc.deposit(0.0)
    with pytest.raises(ValueError, match="Deposit amount must be greater than zero."):
        acc.deposit(-10.0)

def test_withdraw():
    acc = Account("12345", "1111", 100.0)
    new_bal = acc.withdraw(40.0)
    assert new_bal == 60.0
    assert acc.balance == 60.0

def test_withdraw_invalid():
    acc = Account("12345", "1111", 50.0)
    with pytest.raises(ValueError, match="Withdrawal amount must be greater than zero."):
        acc.withdraw(0.0)
    with pytest.raises(ValueError, match="Withdrawal amount must be greater than zero."):
        acc.withdraw(-5.0)
    with pytest.raises(ValueError, match="Insufficient funds."):
        acc.withdraw(100.0)

def test_to_dict_and_from_dict():
    acc = Account("12345", "1111", 200.0)
    d = acc.to_dict()
    assert d == {"account_number": "12345", "pin": "1111", "balance": 200.0}

    acc2 = Account.from_dict(d)
    assert acc2.account_number == acc.account_number
    assert acc2.pin == acc.pin
    assert acc2.balance == acc.balance
