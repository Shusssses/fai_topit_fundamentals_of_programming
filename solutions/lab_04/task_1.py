values = [10, 20, 30]
iterator = iter(values)

print(iterator is values)
print(iter(iterator) is iterator)
print(next(iterator))
print(next(iterator))
print(next(iterator))
#print(next(iterator))

def consume(iterable) -> list:
    result = []
    it = iter(iterable)
    while True:
        try:
            result.append(next(it))
        except StopIteration:
            break
    return result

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

# демонстрационный сценарий
if __name__ == "__main__":
    print("--- Тестирование consume ---")
    print(f"Список: {consume([1, 2, 3])}")
    print(f"Кортеж: {consume((10, 20))}")
    print(f"Строка: {consume('abc')}")
    print(f"Range: {consume(range(3))}")

    # Частично использованный итератор
    it = iter([100, 200, 300])
    next(it)  # Пропускаем 100
    print(f"Частично использованный итератор: {consume(it)}")

    print("\n--- Сравнение повторного обхода ---")
    my_list = [1, 2, 3]
    print(f"Повторный обход списка: {consume(my_list)} и {consume(my_list)}")

    my_iter = iter(my_list)
    consume(my_iter)
    print(f"Повторный обход итератора: {consume(my_iter)}")

    print("\n--- Тестирование my_enumerate ---")
    for idx, val in my_enumerate("hello", start=1):
        print(f"{idx}: {val}")

    print("\n--- Тестирование my_zip ---")
    for pair in my_zip([1, 2, 3], "abc"):
        print(pair)

    gen1 = (x for x in range(5))
    gen2 = (x * 10 for x in range(3))
    print(f"\nZip генераторов: {list(my_zip(gen1, gen2))}")