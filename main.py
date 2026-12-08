"""Лабораторная №4: прототип личных финансов с демонстрацией LSP, ISP, DIP.

Запуск: python main.py
Только стандартная библиотека Python 3.10+.
"""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Protocol


# ISP: маленькие интерфейсы для разных ролей. Подписывать клиентов
# на весь набор методов (читать + писать + выводить) не требуется.
class BalanceReader(Protocol):
    @property
    def balance(self) -> Decimal: ...


class ExpenseAccount(BalanceReader, Protocol):
    def debit(self, amount: Decimal) -> None: ...


class TransactionWriter(Protocol):
    def save(self, transaction: "Transaction") -> None: ...


class TransactionReader(Protocol):
    def all(self) -> list["Transaction"]: ...


class BudgetUpdater(Protocol):
    def register_expense(self, amount: Decimal) -> None: ...
    def alert(self) -> str: ...


class BudgetReader(Protocol):
    @property
    def limit(self) -> Decimal: ...

    @property
    def spent(self) -> Decimal: ...


class Notifier(Protocol):
    def send(self, message: str) -> None: ...


@dataclass(frozen=True)
class Transaction:
    amount: Decimal
    category: str


# LSP: обе реализации гарантируют одинаковый контракт списания:
# положительная сумма <= баланса списывается полностью; иначе ValueError.
class CashAccount:
    def __init__(self, opening_balance: Decimal):
        if opening_balance < 0:
            raise ValueError("Начальный баланс не может быть отрицательным")
        self._balance = opening_balance

    @property
    def balance(self) -> Decimal:
        return self._balance

    def debit(self, amount: Decimal) -> None:
        if not amount.is_finite() or amount <= 0 or amount > self._balance:
            raise ValueError("Сумма должна быть положительной и не превышать баланс")
        self._balance -= amount


class BankAccount:
    def __init__(self, opening_balance: Decimal, bank_name: str):
        if opening_balance < 0:
            raise ValueError("Начальный баланс не может быть отрицательным")
        self._balance = opening_balance
        self.bank_name = bank_name

    @property
    def balance(self) -> Decimal:
        return self._balance

    def debit(self, amount: Decimal) -> None:
        if not amount.is_finite() or amount <= 0 or amount > self._balance:
            raise ValueError("Сумма должна быть положительной и не превышать баланс")
        self._balance -= amount


class MemoryTransactions:
    """Один объект реализует два узких интерфейса — чтение и запись."""

    def __init__(self):
        self._items: list[Transaction] = []

    def save(self, transaction: Transaction) -> None:
        self._items.append(transaction)

    def all(self) -> list[Transaction]:
        return list(self._items)


class MonthlyBudget:
    def __init__(self, limit: Decimal):
        if not limit.is_finite() or limit <= 0:
            raise ValueError("Лимит должен быть положительным")
        self._limit = limit
        self._spent = Decimal("0")

    @property
    def limit(self) -> Decimal:
        return self._limit

    @property
    def spent(self) -> Decimal:
        return self._spent

    def register_expense(self, amount: Decimal) -> None:
        if not amount.is_finite() or amount <= 0:
            raise ValueError("Расход должен быть положительным")
        self._spent += amount

    def alert(self) -> str:
        if self._spent > self._limit:
            return f"Лимит превышен на {self._spent - self._limit:.2f} ₽"
        if self._spent >= self._limit * Decimal("0.8"):
            return "Потрачено не меньше 80% бюджета"
        return "Расход добавлен"


class ConsoleNotifier:
    def send(self, message: str) -> None:
        print("УВЕДОМЛЕНИЕ:", message)


class ExpenseService:
    """DIP: зависит от контрактов, но не от BankAccount/MemoryTransactions/ConsoleNotifier."""

    CATEGORIES = ("еда", "транспорт", "другое")

    def __init__(
        self,
        account: ExpenseAccount,
        writer: TransactionWriter,
        budget: BudgetUpdater,
        notifier: Notifier,
    ):
        self._account = account
        self._writer = writer
        self._budget = budget
        self._notifier = notifier

    def add_expense(self, amount: Decimal, category: str) -> Decimal:
        category = category.strip().lower()
        if category not in self.CATEGORIES:
            raise ValueError("Неизвестная категория")
        # Списание выполняет согласованный контракт ExpenseAccount.
        self._account.debit(amount)
        self._writer.save(Transaction(amount, category))
        self._budget.register_expense(amount)
        self._notifier.send(self._budget.alert())
        return self._account.balance


# ISP: сервис для чтения не зависит от методов списания и сохранения.
class FinanceReport:
    def __init__(self, account: BalanceReader, budget: BudgetReader,
                 transactions: TransactionReader):
        self._account = account
        self._budget = budget
        self._transactions = transactions

    def summary(self) -> str:
        return (f"Баланс: {self._account.balance:.2f} ₽\n"
                f"Бюджет: {self._budget.spent:.2f} ₽ из {self._budget.limit:.2f} ₽")

    def history(self) -> str:
        items = self._transactions.all()
        if not items:
            return "Операций пока нет."
        return "\n".join(f"{i}. {item.category}: {item.amount:.2f} ₽"
                         for i, item in enumerate(items, 1))


def read_amount(raw: str) -> Decimal:
    try:
        amount = Decimal(raw.strip().replace(",", "."))
    except InvalidOperation as exc:
        raise ValueError("Введите число") from exc
    if not amount.is_finite() or amount.as_tuple().exponent < -2:
        raise ValueError("Введите конечную сумму с точностью до копеек")
    return amount


def main() -> None:
    # Композиционный корень: конкретные реализации создаются здесь,
    # а в ExpenseService передаются через абстракции (DIP).
    account = BankAccount(Decimal("10000"), "Учебный банк")
    # Можно заменить строкой ниже — бизнес-логика не изменится (LSP):
    # account = CashAccount(Decimal("10000"))
    transactions = MemoryTransactions()
    budget = MonthlyBudget(Decimal("5000"))
    service = ExpenseService(account, transactions, budget, ConsoleNotifier())
    report = FinanceReport(account, budget, transactions)

    while True:
        print("\n=== Личные финансы: LSP / ISP / DIP ===")
        print("1. Добавить расход")
        print("2. Посмотреть баланс и бюджет")
        print("3. Посмотреть операции")
        print("0. Выход")
        try:
            choice = input("Выберите действие: ").strip()
        except EOFError:
            print("До свидания!")
            break
        if choice == "1":
            try:
                amount = read_amount(input("Сумма расхода: "))
                category = input("Категория (еда/транспорт/другое): ")
                balance = service.add_expense(amount, category)
                print(f"Операция сохранена. Новый баланс: {balance:.2f} ₽")
            except ValueError as exc:
                print("Ошибка:", exc)
            except EOFError:
                print("Ввод завершён.")
                break
        elif choice == "2":
            print(report.summary())
        elif choice == "3":
            print(report.history())
        elif choice == "0":
            print("До свидания!")
            break
        else:
            print("Неизвестная команда.")


if __name__ == "__main__":
    main()
