# p8_task1.py — Домашняя работа 8, продвинутый уровень.
# Задача 1. Инкрементальный агрегатор логов из файла.
#
# Файл лога содержит строки вида:
#     "<timestamp> <user> <action>"
# Нужно прочитать файл построчно, не загружая всё в память,
# и построить сводку.
#
# Подзадачи:
#   6.1. Вернуть словарь {user: количество строк}, читая файл итеративно
#        (через for line in f, без readlines).
#   6.2. Вернуть множество действий (третий столбец) из файла.
#   6.3. Вернуть словарь {user: множество действий} — какие действия
#        делал каждый пользователь (без дубликатов).
#   6.4. Вернуть кортеж (user, action, count) — самая частая пара
#        (пользователь, действие); при равенстве — лексикографически
#        меньшая пара. Считать через while по списку пар.
#   6.5. Вернуть список пользователей, у которых есть действие "login",
#        но нет "logout" (в порядке первого появления в файле).
#        Использовать enumerate и множества.


def user_line_counts(path: str) -> dict[str, int]:
    """{user: количество строк} через итеративное чтение файла."""
    counts = {}
    with open(path, encoding="utf-8") as f:
        # for line in f читает файл по одной строке, а не весь сразу
        for line in f:
            parts = line.split()
            if len(parts) < 3:
                continue  # пропускаем пустые и неполные строки
            user = parts[1]
            counts[user] = counts.get(user, 0) + 1
    return counts


def all_actions(path: str) -> set[str]:
    """Множество всех действий из файла."""
    actions = set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) == 3:
                actions.add(parts[2])
    return actions


def actions_by_user(path: str) -> dict[str, set[str]]:
    """{user: множество действий}."""
    result = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) != 3:
                continue
            user, action = parts[1], parts[2]
            if user not in result:
                result[user] = set()
            result[user].add(action)
    return result


def top_user_action(path: str) -> tuple[str | None, str | None, int]:
    """Самая частая пара (user, action) и её count."""
    # сначала собираем все пары (user, action) в список
    pairs = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if len(parts) == 3:
                pairs.append((parts[1], parts[2]))

    # считаем, сколько раз встречается каждая пара
    counts = {}
    i = 0
    while i < len(pairs):
        pair = pairs[i]
        counts[pair] = counts.get(pair, 0) + 1
        i += 1

    best_pair = None
    best_count = 0
    for pair, count in counts.items():
        # больше count — лучше; при равенстве берём меньшую пару
        if count > best_count or (count == best_count and pair < best_pair):
            best_pair = pair
            best_count = count

    if best_pair is None:
        return None, None, 0
    return best_pair[0], best_pair[1], best_count


def logged_in_not_out(path: str) -> list[str]:
    """Пользователи с login, но без logout, в порядке появления."""
    first_seen = {}      # user -> номер строки, где он встретился впервые
    with_login = set()
    with_logout = set()

    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f):
            parts = line.split()
            if len(parts) != 3:
                continue
            user, action = parts[1], parts[2]
            if user not in first_seen:
                first_seen[user] = line_no
            if action == "login":
                with_login.add(user)
            elif action == "logout":
                with_logout.add(user)

    # разность множеств: есть login, но нет logout
    users = with_login - with_logout
    return sorted(users, key=lambda user: first_seen[user])


# ============================================================
# Assert-тесты
# ============================================================

if __name__ == "__main__":
    import os
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "app.log")
        with open(path, "w", encoding="utf-8") as f:
            f.write("10:00 alice login\n")
            f.write("10:01 bob login\n")
            f.write("10:02 alice upload\n")
            f.write("10:03 alice login\n")
            f.write("10:04 carol login\n")
            f.write("10:05 bob logout\n")
            f.write("10:06 carol upload\n")

        assert user_line_counts(path) == {"alice": 3, "bob": 2, "carol": 2}

        assert all_actions(path) == {"login", "upload", "logout"}

        assert actions_by_user(path) == {
            "alice": {"login", "upload"},
            "bob": {"login", "logout"},
            "carol": {"login", "upload"},
        }

        assert top_user_action(path) == ("alice", "login", 2)

        # login есть у всех, logout только у bob -> alice и carol
        assert logged_in_not_out(path) == ["alice", "carol"]

    # пустой файл
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "empty.log")
        open(path, "w", encoding="utf-8").close()

        assert user_line_counts(path) == {}
        assert all_actions(path) == set()
        assert actions_by_user(path) == {}
        assert top_user_action(path) == (None, None, 0)
        assert logged_in_not_out(path) == []

    print("p8_task6 (advanced): все assert-тесты пройдены.")
