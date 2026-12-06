class StepRangeIterator:
    """Итератор для StepRange.

    Хранит текущее состояние обхода последовательности.
    Каждый итератор независим и может обходить последовательность с собственной позиции.

    Attributes:
        _current: Текущее значение в последовательности.
        _stop: Граница остановки (не включается).
        _step: Шаг между элементами.
    """
    def __init__(self, current, stop, step):
        """Инициализирует итератор.
        Args:
            current: Начальное значение для обхода.
            stop: Граница остановки (не включается).
            step: Шаг между элементами (не может быть нулём).
        """
        self._current = current
        self._stop = stop
        self._step = step

    def __iter__(self):
        # Возвращает сам итератор
        return self

    def __next__(self):
        """Возвращает следующий элемент последовательности.

        Returns:
            Следующее целое число в последовательности.

        Raises:
            StopIteration: Когда последовательность исчерпана.
        """
        if self._step > 0 and self._current >= self._stop:
            raise StopIteration
        if self._step < 0 and self._current <= self._stop:
            raise StopIteration

        value = self._current
        self._current += self._step
        return value


class StepRange:
    """Последовательность целых чисел от start до stop с шагом step.
        Attributes:
            _start: Начальное значение (включается).
            _stop: Конечное значение (не включается).
            _step: Шаг между элементами.
        """
    def __init__(self, start, stop, step):
        # Инициализирует последовательность
        if step == 0:
            raise ValueError("error: step must not be zero")
        self._start = start
        self._stop = stop
        self._step = step

    def __iter__(self):
        # Создаёт новый итератор для обхода последовательности
        return StepRangeIterator(self._start, self._stop, self._step)

    def __len__(self):
        #Возвращает количество элементов в последовательности
        if self._step > 0:
            if self._start >= self._stop:
                return 0
            return (self._stop - self._start - 1) // self._step + 1
        else:
            if self._start <= self._stop:
                return 0
            return (self._start - self._stop - 1) // (-self._step) + 1

    def __contains__(self, value):
        # Проверяет принадлежность значения последовательности
        if not isinstance(value, int):
            return False
        if self._step > 0:
            if not (self._start <= value < self._stop):
                return False
        else:
            if not (self._stop < value <= self._start):
                return False
        return (value - self._start) % self._step == 0

    def __repr__(self):
        # Возвращает отладочное представление объекта
        return f"StepRange({self._start}, {self._stop}, {self._step})"

# функции из задания 1
def my_enumerate(iterable, start = 0):
    it = iter(iterable)
    index = start
    while True:
        try:
            yield index, next(it)
            index += 1
        except StopIteration:
            break


def my_zip(first, second):
    it1 = iter(first)
    it2 = iter(second)
    while True:
        try:
            val1 = next(it1)
            val2 = next(it2)
            yield val1, val2
        except StopIteration:
            break

if __name__ == "__main__":
    print("--- Базовые случаи ---")
    print(list(StepRange(0, 5, 1)))
    print(list(StepRange(5, 0, -1)))
    print(list(StepRange(0, 0, 1)))
    print(list(StepRange(0, 5, -1)))
    print(list(StepRange(2, 11, 3)))

    print("\n--- Нулевой шаг ---")
    try:
        StepRange(0, 10, 0)
    except ValueError as e:
        print(f"Поймано: {e}")

    print("\n--- Повторный обход ---")
    r = StepRange(1, 10, 2)
    print(list(r))
    print(list(r))

    print("\n--- Два независимых итератора ---")
    r = StepRange(0, 20, 3)
    it1 = iter(r)
    it2 = iter(r)
    print(f"it1 is it2: {it1 is it2}")
    for _ in range(3):
        print(f"it1: {next(it1)}, it2: {next(it2)}")

    print("\n--- len() ---")
    print(len(StepRange(0, 10, 2)))
    print(len(StepRange(10, 0, -3)))
    print(len(StepRange(0, 0, 1)))

    print("\n--- __contains__ (без перебора) ---")
    r = StepRange(0, 100, 3)
    print(51 in r)
    print(52 in r)
    print(99 in r)
    print(100 in r)

    print("\n--- Сравнение скорости ---")
    import time
    big = StepRange(0, 10_000_000, 3)

    t0 = time.perf_counter()
    res1 = 9_999_999 in big
    t1 = time.perf_counter()
    print(f"__contains__: {(t1-t0)*1000:.4f} мс")

    t0 = time.perf_counter()
    res2 = False
    for x in big:
        if x == 9_999_999:
            res2 = True
            break
    t1 = time.perf_counter()
    print(f"перебор:     {(t1-t0)*1000:.2f} мс")

    print('\n--- Проверка my_enumerate() и my_zip() из задания 1 ---')
    print('Enumerate:')
    for idx, val in my_enumerate(StepRange(0, 7, 2)):
        print(f"{idx}: {val}")
    print('\nZip:')
    for pair in my_zip(StepRange(0, 8, 2), StepRange(1, 8, 2)):
        print(pair)