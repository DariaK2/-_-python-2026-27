"""
Задача 5 (advanced). Таблица оценок: аналитика по студентам.

Таблица — список списков: строки — студенты, столбцы — оценки.
Имена студентов — отдельный список names той же длины.

5.1. Верните плоский список всех оценок.
5.2. Верните список средних оценок по студентам.
5.3. Верните список имён студентов со средним >= 4.5.
5.4. Верните dict: {имя: средняя оценка}.
5.5. Верните список имён студентов, отсортированных
     по средней оценке по убыванию.
"""


def flat(grades):
    result = []
    for row in grades:
        for grade in row:
            result.append(grade)
    return result


def averages(grades):
    return [sum(row) / len(row) for row in grades]


def top_students(names, grades):
    result = []
    for name, avg in zip(names, averages(grades)):
        if avg >= 4.5:
            result.append(name)
    return result


def name_to_average(names, grades):
    return dict(zip(names, averages(grades)))


def sorted_names(names, grades):
    avg_by_name = name_to_average(names, grades)
    return sorted(names, key=lambda name: avg_by_name[name], reverse=True)


if __name__ == "__main__":
    names = ["Ann", "Bob", "Cara"]
    grades = [[5, 5, 4], [3, 3, 4], [5, 5, 5]]
    assert flat(grades) == [5, 5, 4, 3, 3, 4, 5, 5, 5]
    assert averages(grades) == [14 / 3, 10 / 3, 5.0]
    # В исходном тесте ожидалось ["Cara"], но средний балл Ann —
    # 14 / 3 = 4.67, это тоже >= 4.5, как требует условие 5.3
    assert top_students(names, grades) == ["Ann", "Cara"]
    assert name_to_average(names, grades) == {
        "Ann": 14 / 3,
        "Bob": 10 / 3,
        "Cara": 5.0,
    }
    assert sorted_names(names, grades) == ["Cara", "Ann", "Bob"]
    print("task5 (advanced): все тесты пройдены.")
