from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation


@dataclass
class FinancialReport:
    sections: list[str] = field(default_factory=list)

    def add_section(self, text: str) -> None:
        self.sections.append(text)

    def render(self) -> str:
        return "\n".join(self.sections)


class ReportBuilder(ABC):
    @abstractmethod
    def reset(self) -> None: ...

    @abstractmethod
    def build_header(self, month: str) -> None: ...

    @abstractmethod
    def build_income(self, income: Decimal) -> None: ...

    @abstractmethod
    def build_expenses(self, expenses: Decimal) -> None: ...

    @abstractmethod
    def build_balance(self, balance: Decimal) -> None: ...

    @abstractmethod
    def get_result(self) -> FinancialReport: ...


class ShortReportBuilder(ReportBuilder):
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self._report = FinancialReport()

    def build_header(self, month: str) -> None:
        self._report.add_section(f"КРАТКИЙ ОТЧЁТ: {month}")

    def build_income(self, income: Decimal) -> None:
        self._report.add_section(f"Доходы: {income:.2f} руб.")

    def build_expenses(self, expenses: Decimal) -> None:
        self._report.add_section(f"Расходы: {expenses:.2f} руб.")

    def build_balance(self, balance: Decimal) -> None:
        self._report.add_section(f"Итог: {balance:.2f} руб.")

    def get_result(self) -> FinancialReport:
        return self._report


class DetailedReportBuilder(ReportBuilder):
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self._report = FinancialReport()

    def build_header(self, month: str) -> None:
        self._report.add_section(f"========== ФИНАНСОВЫЙ ОТЧЁТ ЗА {month.upper()} ==========")

    def build_income(self, income: Decimal) -> None:
        self._report.add_section(f"[1] Всего получено доходов: {income:.2f} руб.")

    def build_expenses(self, expenses: Decimal) -> None:
        self._report.add_section(f"[2] Всего совершено расходов: {expenses:.2f} руб.")

    def build_balance(self, balance: Decimal) -> None:
        result = "Расходы не превысили доходы." if balance >= 0 else "Расходы превысили доходы."
        self._report.add_section(f"[3] Финансовый результат: {balance:.2f} руб.\n{result}")

    def get_result(self) -> FinancialReport:
        return self._report


class ReportDirector:
    def make_monthly_report(self, builder: ReportBuilder, month: str,
                            income: Decimal, expenses: Decimal) -> FinancialReport:
        if not income.is_finite() or not expenses.is_finite() or income < 0 or expenses < 0:
            raise ValueError("Доходы и расходы должны быть неотрицательными числами.")
        builder.reset()
        builder.build_header(month)
        builder.build_income(income)
        builder.build_expenses(expenses)
        builder.build_balance(income - expenses)
        return builder.get_result()


def read_amount(prompt: str, positive: bool = False) -> Decimal:
    while True:
        try:
            value = Decimal(input(prompt).strip().replace(',', '.'))
            if value.is_finite() and (value > 0 if positive else value >= 0):
                return value
        except InvalidOperation:
            pass
        print("Введите корректное положительное число." if positive else "Введите неотрицательное число.")


def main() -> None:
    print("=== Builder: формирование финансового отчёта ===")
    month = input("Месяц: ").strip() or "Текущий месяц"
    income = read_amount("Доходы (руб.): ")
    expenses = read_amount("Расходы (руб.): ")
    kind = input("Тип отчёта (1 — краткий, 2 — подробный): ").strip()
    builder = DetailedReportBuilder() if kind == "2" else ShortReportBuilder()
    report = ReportDirector().make_monthly_report(builder, month, income, expenses)
    print("\n" + report.render())


if __name__ == "__main__":
    main()
