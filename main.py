from abc import ABC, abstractmethod


class TaskState(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def start(self, task: 'Task') -> str:
        pass

    @abstractmethod
    def complete(self, task: 'Task') -> str:
        pass

    @abstractmethod
    def reopen(self, task: 'Task') -> str:
        pass


class CreatedState(TaskState):
    @property
    def name(self):
        return 'Создана'

    def start(self, task):
        task.set_state(InProgressState())
        return 'Работа над задачей начата.'

    def complete(self, task):
        return 'Сначала необходимо начать задачу.'

    def reopen(self, task):
        return 'Задача уже открыта.'


class InProgressState(TaskState):
    @property
    def name(self):
        return 'В процессе'

    def start(self, task):
        return 'Задача уже в процессе выполнения.'

    def complete(self, task):
        task.set_state(CompletedState())
        return 'Задача выполнена.'

    def reopen(self, task):
        return 'Повторно открыть можно только выполненную задачу.'


class CompletedState(TaskState):
    @property
    def name(self):
        return 'Выполнена'

    def start(self, task):
        return 'Сначала откройте задачу повторно.'

    def complete(self, task):
        return 'Задача уже выполнена.'

    def reopen(self, task):
        task.set_state(CreatedState())
        return 'Задача открыта повторно.'


class Task:
    def __init__(self, title: str):
        self.title = title
        self._state: TaskState = CreatedState()

    def set_state(self, state: TaskState) -> None:
        self._state = state

    def get_status(self) -> str:
        return self._state.name

    def start(self) -> str:
        return self._state.start(self)

    def complete(self) -> str:
        return self._state.complete(self)

    def reopen(self) -> str:
        return self._state.reopen(self)


class FinanceApp:
    def run(self) -> None:
        print('=== Планирование финансовых задач: State ===')
        title = input('Название задачи: ').strip()
        if not title:
            title = 'Оплатить счета'
        task = Task(title)
        actions = {'1': task.start, '2': task.complete, '3': task.reopen}
        while True:
            print(f'\nЗадача: {task.title} | Статус: {task.get_status()}')
            print('1. Начать\n2. Завершить\n3. Открыть повторно\n0. Выход')
            choice = input('Выбор: ').strip()
            if choice == '0':
                break
            if choice in actions:
                print(actions[choice]())
            else:
                print('Неизвестная команда.')


if __name__ == '__main__':
    FinanceApp().run()
