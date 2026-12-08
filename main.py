def main():
    balance = 10000.0
    budget_limit = 5000.0
    spent = 0.0
    transactions = []

    while True:
        print("\nЛичные финансы: ")
        print("1. Добавить расход")
        print("2. Посмотреть баланс и бюджет")
        print("3. Посмотреть операции")
        print("0. Выход")
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            try:
                amount = float(input("Сумма расхода: ").replace(",", "."))
            except ValueError:
                print("Ошибка: введите число.")
                continue
            if not 0 < amount <= balance:
                print("Ошибка: сумма должна быть положительной и не превышать баланс.")
                continue
            category = input("Категория (еда/транспорт/другое): ").strip().lower()
            if category not in ("еда", "транспорт", "другое"):
                print("Неизвестная категория.")
                continue
            # Здесь одновременно ввод, проверка, сохранение, расчёт и уведомление.
            transactions.append({"amount": amount, "category": category})
            balance -= amount
            spent += amount
            print(f"Операция сохранена. Новый баланс: {balance:.2f} ₽")
            if spent > budget_limit:
                print(f"УВЕДОМЛЕНИЕ: лимит превышен на {spent - budget_limit:.2f} ₽")
            elif spent >= budget_limit * 0.8:
                print("УВЕДОМЛЕНИЕ: потрачено не меньше 80% бюджета")
            else:
                print("УВЕДОМЛЕНИЕ: расход добавлен")
        elif choice == "2":
            print(f"Баланс: {balance:.2f} ₽")
            print(f"Бюджет: {spent:.2f} ₽ из {budget_limit:.2f} ₽")
        elif choice == "3":
            if not transactions:
                print("Операций пока нет.")
            for i, t in enumerate(transactions, 1):
                print(f"{i}. {t['category']}: {t['amount']:.2f} ₽")
        elif choice == "0":
            print("До свидания!")
            break
        else:
            print("Неизвестная команда.")


if __name__ == "__main__":
    main()
