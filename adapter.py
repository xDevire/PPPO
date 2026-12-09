from abc import ABC, abstractmethod
from decimal import Decimal


class TransactionSource(ABC):
    @abstractmethod
    def get_transactions(self) -> list[dict]:
        pass


class BankAPI:
    def fetch_operations(self) -> list[dict]:
        return [
            {'operation_id': 1, 'amount_minor': -125050, 'merchant': 'Продукты'},
            {'operation_id': 2, 'amount_minor': 300000, 'merchant': 'Возврат'},
            {'operation_id': 3, 'amount_minor': -45000, 'merchant': 'Транспорт'},
        ]


class BankAdapter(TransactionSource):
    def __init__(self, bank: BankAPI):
        self._bank = bank

    def get_transactions(self) -> list[dict]:
        result = []
        for item in self._bank.fetch_operations():
            amount = Decimal(item['amount_minor']) / 100
            result.append({'id': item['operation_id'], 'sum': abs(amount),
                           'type': 'расход' if amount < 0 else 'доход',
                           'category': item['merchant']})
        return result


class FinanceApp:
    def __init__(self, source: TransactionSource):
        self._source = source

    def run(self) -> None:
        print('=== Импорт банковских операций ===')
        for item in self._source.get_transactions():
            print(f"#{item['id']} | {item['type']} | {item['sum']:.2f} руб. | {item['category']}")


if __name__ == '__main__':
    FinanceApp(BankAdapter(BankAPI())).run()
