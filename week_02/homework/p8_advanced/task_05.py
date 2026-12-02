# p8_task5.py — Домашняя работа 8, продвинутый уровень.
# Задача 5. Скользящее окно по логу сессий с кортежами.
#
# Сессии — список кортежей (user, start, end), start/end — int.
# Гарантируется, что start <= end, но интервалы могут пересекаться.
#
# Подзадачи:
#   10.1. Вернуть кортеж (min_start, max_end) — общий диапазон времени.
#   10.2. Вернуть список кортежей (user, start, end) в порядке start,
#         при равенстве — по user (сортировка стабильна).
#   10.3. Вернуть максимальное число одновременно активных сессий
#         (через события +1/-1 и while по отсортированным событиям).
#   10.4. Вернуть множество пользователей, у которых был хотя бы
#         один интервал, полностью содержащийся в другом
#         (через двойной while).
#   10.5. Вернуть словарь {user: суммарное время, покрытое
#         объединением его сессий} (учёт пересечений, через while).


def time_span(
        sessions: list[tuple[str, int, int]]
) -> tuple[int | None, int | None]:
    """Общий диапазон времени."""
    if not sessions:
        return None, None
    starts = [start for user, start, end in sessions]
    ends = [end for user, start, end in sessions]
    return min(starts), max(ends)


def sorted_sessions(
        sessions: list[tuple[str, int, int]]
) -> list[tuple[str, int, int]]:
    """Сортировка по (start, user)."""
    return sorted(sessions, key=lambda s: (s[1], s[0]))


def max_concurrent(sessions: list[tuple[str, int, int]]) -> int:
    """Максимальное число одновременно активных сессий."""
    events = []
    for user, start, end in sessions:
        events.append((start, 1))   # сессия началась
        events.append((end, -1))    # сессия закончилась
    # при одинаковом времени -1 идёт раньше +1: закончившаяся
    # сессия не пересекается с той, что начинается в этот момент
    events.sort()

    current = 0
    best = 0
    i = 0
    while i < len(events):
        current += events[i][1]
        if current > best:
            best = current
        i += 1
    return best


def contained_users(sessions: list[tuple[str, int, int]]) -> set[str]:
    """Пользователи с интервалом, вложенным в другой интервал."""
    result = set()
    i = 0
    while i < len(sessions):
        user, start, end = sessions[i]
        j = 0
        while j < len(sessions):
            other_start, other_end = sessions[j][1], sessions[j][2]
            inside = other_start <= start and end <= other_end
            same = (start, end) == (other_start, other_end)
            # одинаковые интервалы не считаем вложенными (см. тест)
            if i != j and inside and not same:
                result.add(user)
                break
            j += 1
        i += 1
    return result


def merged_duration_by_user(
        sessions: list[tuple[str, int, int]]
) -> dict[str, int]:
    """{user: длина объединения его интервалов}."""
    # собираем интервалы каждого пользователя
    by_user = {}
    for user, start, end in sessions:
        by_user.setdefault(user, []).append((start, end))

    result = {}
    for user, intervals in by_user.items():
        intervals.sort()
        total = 0
        cur_start, cur_end = intervals[0]
        i = 1
        while i < len(intervals):
            start, end = intervals[i]
            if start <= cur_end:
                # пересекается с текущим — расширяем его
                cur_end = max(cur_end, end)
            else:
                # не пересекается — закрываем текущий и начинаем новый
                total += cur_end - cur_start
                cur_start, cur_end = start, end
            i += 1
        total += cur_end - cur_start
        result[user] = total
    return result


# ============================================================
# Assert-тесты
# ============================================================

if __name__ == "__main__":
    S = [
        ("alice", 0, 10),
        ("bob", 5, 15),
        ("alice", 20, 30),
        ("carol", 8, 9),
    ]

    assert time_span(S) == (0, 30)
    assert time_span([]) == (None, None)

    assert sorted_sessions(S) == [
        ("alice", 0, 10),
        ("bob", 5, 15),
        ("carol", 8, 9),
        ("alice", 20, 30),
    ]
    assert sorted_sessions([]) == []

    assert max_concurrent(S) == 3
    assert max_concurrent([]) == 0

    assert contained_users(S) == {"carol"}
    assert contained_users([("a", 0, 5), ("b", 0, 5)]) == set()

    assert merged_duration_by_user(S) == {"alice": 20, "bob": 10, "carol": 1}
    assert merged_duration_by_user([("a", 0, 10), ("a", 5, 15)]) == {"a": 15}
    assert merged_duration_by_user([]) == {}

    print("p8_task10 (advanced): все assert-тесты пройдены.")
