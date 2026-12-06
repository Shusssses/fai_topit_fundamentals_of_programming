from abc import ABC, abstractmethod
from datetime import datetime
from typing import Iterator, Callable, Optional

class CourseEvent(ABC):
    """Абстрактный базовый класс для всех событий учебного курса.
    Определяет общий интерфейс: student_id, timestamp, describe().
    Наследники обязаны реализовать student_id и describe().
    """

    def __init__(self, student_id: str, timestamp: Optional[datetime] = None) -> None:
        if not student_id:
            raise ValueError("student_id cannot be empty")
        self._student_id = student_id
        self._timestamp = timestamp or datetime.now()

    @property
    def student_id(self) -> str:
        """Идентификатор студента, связанного с событием."""
        return self._student_id

    @property
    def timestamp(self) -> datetime:
        """Время создания события."""
        return self._timestamp

    @abstractmethod
    def describe(self) -> str:
        """Возвращает человекочитаемое описание события."""
        pass

    def __repr__(self) -> str:
        return f"{type(self).__name__}(student_id={self._student_id!r})"


class SubmissionEvent(CourseEvent):
    """Событие сдачи лабораторной работы."""

    def __init__(
        self,
        student_id: str,
        laboratory_id: str,
        attempt: int,
        score: float,
        comment: str = "",
        timestamp: Optional[datetime] = None,
    ) -> None:
        super().__init__(student_id, timestamp)
        self._laboratory_id = laboratory_id
        self._attempt = attempt
        self._score = score
        self._comment = comment

    @property
    def score(self) -> float:
        return self._score

    def describe(self) -> str:
        base = (
            f"[{self._timestamp:%Y-%m-%d %H:%M}] "
            f"{self._student_id} сдал {self._laboratory_id} "
            f"(попытка {self._attempt}) на {self._score}"
        )
        if self._comment:
            base += f" — {self._comment}"
        return base


class AttendanceEvent(CourseEvent):
    """Событие посещения занятия."""

    def __init__(
        self,
        student_id: str,
        lesson_id: str,
        present: bool,
        timestamp: Optional[datetime] = None,
    ) -> None:
        super().__init__(student_id, timestamp)
        self._lesson_id = lesson_id
        self._present = present

    def describe(self) -> str:
        status = "присутствовал" if self._present else "отсутствовал"
        return (
            f"[{self._timestamp:%Y-%m-%d %H:%M}] "
            f"{self._student_id} {status} на {self._lesson_id}"
        )


class CommentEvent(CourseEvent):
    """Текстовая обратная связь от преподавателя."""

    def __init__(
        self,
        student_id: str,
        text: str,
        timestamp: Optional[datetime] = None,
    ) -> None:
        super().__init__(student_id, timestamp)
        self._text = text

    def describe(self) -> str:
        return (
            f"[{self._timestamp:%Y-%m-%d %H:%M}] "
            f"Комментарий для {self._student_id}: {self._text}"
        )


class DeadlineEvent(CourseEvent):
    """Событие-дедлайн (практическое расширение)."""

    def __init__(
        self,
        student_id: str,
        laboratory_id: str,
        deadline: datetime,
        timestamp: Optional[datetime] = None,
    ) -> None:
        super().__init__(student_id, timestamp)
        self._laboratory_id = laboratory_id
        self._deadline = deadline

    def describe(self) -> str:
        return (
            f"[{self._timestamp:%Y-%m-%d %H:%M}] "
            f"Дедлайн {self._laboratory_id} для {self._student_id}: "
            f"{self._deadline:%Y-%m-%d %H:%M}"
        )

class CourseJournal:
    """Журнал событий учебного курса.
    Хранит события в порядке добавления. Поддерживает стандартные
    протоколы Python: len(), iter(), [].
    """

    def __init__(self) -> None:
        self._events: list[CourseEvent] = []

    def add(self, event: CourseEvent) -> None:
        """Добавляет событие в журнал."""
        self._events.append(event)

    def __len__(self) -> int:
        return len(self._events)

    def __iter__(self) -> Iterator[CourseEvent]:
        return iter(self._events)

    def __getitem__(self, key):
        """Поддерживает и индексацию (journal[0]), и срезы (journal[1:3])."""
        return self._events[key]

    def __str__(self) -> str:
        return f"Журнал ({len(self._events)} событий)"

    def __repr__(self) -> str:
        return f"CourseJournal(events={len(self._events)})"

    def events_for_student(self, student_id: str) -> Iterator[CourseEvent]:
        """Лениво выдаёт все события указанного студента."""
        for event in self._events:
            if event.student_id == student_id:
                yield event

    def events_by_type(self, event_type: type) -> Iterator[CourseEvent]:
        """Лениво выдаёт все события указанного типа."""
        for event in self._events:
            if isinstance(event, event_type):
                yield event

    def summary(self) -> dict:
        """Возвращает агрегированную статистику без раскрытия внутреннего списка."""
        by_student: dict[str, int] = {}
        by_type: dict[str, int] = {}
        for event in self._events:
            by_student[event.student_id] = by_student.get(event.student_id, 0) + 1
            type_name = type(event).__name__
            by_type[type_name] = by_type.get(type_name, 0) + 1
        return {
            "total": len(self._events),
            "by_student": by_student,
            "by_type": by_type,
        }

def render_timeline(events) -> str:
    """Формирует временную шкалу, вызывая describe() у каждого события.
    Не использует isinstance — опирается на общий интерфейс.
    Работает с любым итерируемым объектом, элементы которого имеют describe().
    """
    sorted_events = sorted(events, key=lambda e: e.timestamp)
    return "\n".join(event.describe() for event in sorted_events)

class ScoreView:
    """Ленивое представление только оценок из событий сдачи.
    Отдельный итерируемый объект — поддерживает повторный обход,
    в отличие от генератора.
    """

    def __init__(self, journal: CourseJournal) -> None:
        self._journal = journal

    def __iter__(self) -> Iterator[float]:
        """Каждый вызов создаёт НОВЫЙ генератор — поэтому повторный обход работает."""
        for event in self._journal:
            if isinstance(event, SubmissionEvent):
                yield event.score

    def __repr__(self) -> str:
        return "ScoreView(<journal>)"

class FilteredJournalView:
    """Ленивое представление журнала с фильтрацией по предикату.
    Принимает журнал и функцию-предикат. Поддерживает повторный обход.
    """

    def __init__(self, journal: CourseJournal, predicate: Callable[[CourseEvent], bool]) -> None:
        self._journal = journal
        self._predicate = predicate

    def __iter__(self) -> Iterator[CourseEvent]:
        for event in self._journal:
            if self._predicate(event):
                yield event

    def __len__(self) -> int:
        return sum(1 for _ in self)

    def __repr__(self) -> str:
        return f"FilteredJournalView(<journal>, predicate={self._predicate})"

if __name__ == "__main__":
    # Фиксированные времена для воспроизводимости вывода
    t = [
        datetime(2026, 12, 1, 9, 0),
        datetime(2026, 12, 1, 10, 30),
        datetime(2026, 12, 1, 14, 0),
        datetime(2026, 12, 2, 9, 0),
        datetime(2026, 12, 2, 11, 0),
        datetime(2026, 12, 3, 9, 0),
        datetime(2026, 12, 3, 15, 0),
        datetime(2026, 12, 4, 10, 0),
        datetime(2026, 12, 5, 9, 0),
        datetime(2026, 12, 5, 14, 0),
        datetime(2026, 12, 6, 9, 0),
        datetime(2026, 12, 6, 16, 0),
    ]

    print("--- Создание журнала и добавление событий ---")
    journal = CourseJournal()

    # 3 студента, 12 событий разных типов, 2 попытки одной работы
    journal.add(AttendanceEvent("S001", "lecture_01", True, t[0]))
    journal.add(SubmissionEvent("S001", "lab_01", 1, 70.0, "Неплохо, но можно лучше", t[1]))
    journal.add(CommentEvent("S001", "Подтянуть итераторы", t[2]))
    journal.add(AttendanceEvent("S002", "lecture_01", True, t[0]))
    journal.add(SubmissionEvent("S002", "lab_01", 1, 85.0, timestamp=t[3]))
    journal.add(SubmissionEvent("S001", "lab_01", 2, 95.0, "Отлично!", t[4]))  # 2-я попытка той же лабы
    journal.add(AttendanceEvent("S003", "lecture_01", False, t[0]))
    journal.add(SubmissionEvent("S003", "lab_01", 1, 60.0, timestamp=t[5]))
    journal.add(CommentEvent("S002", "Молодец, так держать", t[6]))
    journal.add(SubmissionEvent("S003", "lab_01", 2, 80.0, timestamp=t[7]))
    journal.add(AttendanceEvent("S001", "lecture_02", True, t[8]))
    journal.add(SubmissionEvent("S002", "lab_02", 1, 90.0, timestamp=t[9]))

    # Практическое расширение: DeadlineEvent
    journal.add(DeadlineEvent("S001", "lab_02", datetime(2026, 12, 10, 23, 59), t[10]))
    journal.add(DeadlineEvent("S002", "lab_02", datetime(2026, 12, 10, 23, 59), t[11]))

    print(journal)
    print(repr(journal))

    print("\n--- Выборка событий одного студента ---")
    for event in journal.events_for_student("S001"):
        print(f"  {event.describe()}")

    print("\n--- Выборка событий одного типа ---")
    for event in journal.events_by_type(SubmissionEvent):
        print(f"  {event.describe()}")

    print("\n--- Срез журнала (события с 3 по 6) ---")
    for event in journal[2:6]:
        print(f"  {event.describe()}")

    print("\n--- Доступ по индексу ---")
    print(f"Первое событие: {journal[0].describe()}")
    print(f"Последнее событие: {journal[-1].describe()}")

    print("\n--- Временная шкала (полиморфный render_timeline) ---")
    print(render_timeline(journal))

    print("\n--- render_timeline работает с ЛЮБЫМ итерируемым объектом ---")
    # Передаём не весь журнал, а выборку
    print("Только события S001:")
    print(render_timeline(journal.events_for_student("S001")))

    print("\n--- Статистика через summary() ---")
    stats = journal.summary()
    print(f"Всего событий: {stats['total']}")
    print(f"По студентам: {stats['by_student']}")
    print(f"По типам: {stats['by_type']}")

    print("\n--- ScoreView: ленивое представление оценок ---")
    scores = ScoreView(journal)
    print(f"Представление: {scores!r}")

    # Первый обход — считаем сумму
    total = sum(scores)
    print(f"Сумма оценок: {total}")

    # Повторный обход работает! (в отличие от генератора)
    scores_list = list(scores)
    print(f"Все оценки: {scores_list}")
    print(f"Средний балл: {sum(scores_list) / len(scores_list):.2f}")
    print(f"Максимальный: {max(scores)}")
    print(f"Минимальный: {min(scores)}")

    print("\n--- FilteredJournalView: фильтрация через именованную функцию ---")

    def is_high_score(event: CourseEvent) -> bool:
        """Предикат: событие сдачи с баллом >= 80."""
        return isinstance(event, SubmissionEvent) and event.score >= 80

    view1 = FilteredJournalView(journal, is_high_score)
    print(f"События с высоким баллом ({len(view1)} шт.):")
    for event in view1:
        print(f"  {event.describe()}")

    # Повторный обход представления
    print("Повторный обход того же представления:")
    for event in view1:
        print(f"  {event.describe()}")

    print("\n--- FilteredJournalView: фильтрация через lambda ---")
    view2 = FilteredJournalView(journal, lambda e: e.student_id == "S002")
    print("События студента S002:")
    for event in view2:
        print(f"  {event.describe()}")

    print("\n--- Расширяемость: DeadlineEvent работает с render_timeline ---")
    print("render_timeline не менялся, но новый тип события корректно обрабатывается:")
    print(render_timeline(journal.events_by_type(DeadlineEvent)))