from decimal import Decimal, InvalidOperation


class Bill:
    def __init__(self, balance: Decimal):
        self.balance = balance

    def debit(self, amount: Decimal) -> None:
        if amount > self.balance:
            raise ValueError('Недостаточно средств')
        self.balance -= amount


class Transaction:
    def __init__(self):
        self.operations = []

    def add(self, amount: Decimal, category: str) -> None:
        self.operations.append((amount, category))


class Budget:
    def __init__(self, limit: Decimal):
        self.limit = limit
        self.spent = Decimal('0')

    def register_expense(self, amount: Decimal) -> Decimal:
        self.spent += amount
        return self.limit - self.spent


class Notification:
    def send(self, remaining: Decimal) -> str:
        if remaining < 0:
            return f'Лимит превышен на {-remaining:.2f} руб.'
        return 'Расход успешно добавлен'


class FinanceFacade:
    def __init__(self):
        self._bill = Bill(Decimal('10000'))
        self._transaction = Transaction()
        self._budget = Budget(Decimal('5000'))
        self._notification = Notification()

    def add_expense(self, amount: Decimal, category: str) -> dict:
        if not amount.is_finite() or amount <= 0 or not category.strip():
            raise ValueError('Укажите положительную сумму и категорию')
        if amount != amount.quantize(Decimal('0.01')):
            raise ValueError('Не более двух знаков после запятой')
        self._bill.debit(amount)
        self._transaction.add(amount, category.strip())
        remaining = self._budget.register_expense(amount)
        return {'balance': self._bill.balance, 'remaining': remaining,
                'message': self._notification.send(remaining)}

    def get_status(self) -> dict:
        return {'balance': self._bill.balance,
                'remaining': self._budget.limit - self._budget.spent,
                'operations': list(self._transaction.operations)}


class FinanceApp:
    def __init__(self, facade: FinanceFacade):
        self._facade = facade

    def run(self) -> None:
        while True:
            print('\n1. Добавить расход\n2. Баланс и история\n0. Выход')
            choice = input('Выбор: ').strip()
            if choice == '0':
                break
            if choice == '1':
                try:
                    amount = Decimal(input('Сумма: ').replace(',', '.'))
                    category = input('Категория: ')
                    result = self._facade.add_expense(amount, category)
                    print(result['message'])
                except (ValueError, InvalidOperation) as error:
                    print('Ошибка:', error)
                    continue
            elif choice == '2':
                result = self._facade.get_status()
                for amount, category in result['operations']:
                    print(f'{category}: {amount:.2f} руб.')
            else:
                print('Неизвестная команда')
                continue
            print(f"Баланс: {result['balance']:.2f} руб.")
            print(f"Остаток бюджета: {result['remaining']:.2f} руб.")


if __name__ == '__main__':
    FinanceApp(FinanceFacade()).run()
