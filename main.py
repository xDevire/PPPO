from decimal import Decimal, InvalidOperation
from finance.models import Account, Budget, TransactionRepository
from finance.rules import BudgetExceededRule, BudgetWarningRule, LargeExpenseRule
from finance.services import ExpenseService


def read_amount() -> Decimal | None:
    try:
        return Decimal(input("Сумма расхода: ").strip().replace(",", "."))
    except InvalidOperation:
        print("Ошибка: введите число.")
        return None


def main() -> None:
    account = Account(balance=Decimal("10000"))
    budget = Budget(limit=Decimal("5000"))
    repository = TransactionRepository()
    service = ExpenseService(
        account=account,
        budget=budget,
        repository=repository,
        rules=[BudgetExceededRule(), BudgetWarningRule(), LargeExpenseRule()],
    )

    while True:
        print("\nЛичные финансы: ")
        print("1. Добавить расход")
        print("2. Посмотреть баланс и бюджет")
        print("3. Посмотреть операции")
        print("0. Выход")
        choice = input("Выберите действие: ").strip()
        if choice == "1":
            amount = read_amount()
            if amount is None:
                continue
            category = input("Категория: ")
            try:
                result = service.add_expense(amount, category)
            except ValueError as exc:
                print(f"Ошибка: {exc}")
                continue
            print(f"Баланс: {result.balance:.2f} ₽")
            print(f"Остаток бюджета: {result.budget_remainder:.2f} ₽")
            for message in result.messages:
                print(f"УВЕДОМЛЕНИЕ: {message}")
        elif choice == "2":
            print(f"Баланс: {account.balance:.2f} ₽")
            print(f"Бюджет: {budget.spent:.2f} ₽ из {budget.limit:.2f} ₽")
            print(f"Остаток: {budget.remainder:.2f} ₽")
        elif choice == "3":
            transactions = repository.all()
            if not transactions:
                print("Операций пока нет.")
            for i, transaction in enumerate(transactions, 1):
                print(f"{i}. {transaction.category}: {transaction.amount:.2f} ₽")
        elif choice == "0":
            print("До свидания!")
            return
        else:
            print("Неизвестная команда.")


if __name__ == "__main__":
    main()
