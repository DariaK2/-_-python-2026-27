# p8_task4.py — Домашняя работа 4, продвинутый уровень.
# Задача 4. Валидатор пакетов зависимостей.
#
# Пакеты описаны словарём {пакет: множество зависимостей}.
# Зависимости — имена других пакетов.
#
# Подзадачи:
#   9.1. Вернуть множество пакетов, от которых никто не зависит
#        (листья: нет входящих рёбер).
#   9.2. Вернуть множество пакетов, у которых нет зависимостей
#        (корни: пустое множество зависимостей).
#   9.3. Вернуть True, если есть цикл зависимостей
#        (простой DFS с while и множеством visited/stack).
#   9.4. Вернуть список пакетов в порядке топологической сортировки
#        (Kahn: while + словарь входящих степеней + множество готовых).
#        Если есть цикл — вернуть пустой список.
#   9.5. Вернуть словарь {пакет: число транзитивных зависимостей}
#        (все достижимые пакеты, без самого пакета).


def leaf_packages(graph: dict[str, set[str]]) -> set[str]:
    """Пакеты, от которых никто не зависит."""
    # все пакеты, которые у кого-то стоят в зависимостях
    used = set()
    for deps in graph.values():
        used |= deps
    return set(graph) - used


def root_packages(graph: dict[str, set[str]]) -> set[str]:
    """Пакеты без зависимостей."""
    return {package for package, deps in graph.items() if not deps}


def has_cycle(graph: dict[str, set[str]]) -> bool:
    """True, если есть цикл зависимостей."""
    visited = set()   # пакеты, которые уже полностью проверены
    on_path = set()   # пакеты на текущем пути обхода

    for start in graph:
        if start in visited:
            continue
        # в стеке храним пакет и список его ещё не просмотренных зависимостей
        stack = [(start, list(graph.get(start, set())))]
        on_path.add(start)

        while stack:
            package, deps = stack[-1]
            if not deps:
                # все зависимости просмотрены — уходим с пути
                stack.pop()
                on_path.discard(package)
                visited.add(package)
                continue

            dep = deps.pop()
            if dep in on_path:
                return True  # вернулись в пакет на текущем пути — цикл
            if dep not in visited:
                on_path.add(dep)
                stack.append((dep, list(graph.get(dep, set()))))

    return False


def topo_order(graph: dict[str, set[str]]) -> list[str]:
    """Топологический порядок или [] при цикле."""
    # входящая степень пакета = сколько у него зависимостей
    in_degree = {package: len(deps) for package, deps in graph.items()}

    # кто от кого зависит: utils -> [lib, app]
    dependents = {package: [] for package in graph}
    for package, deps in graph.items():
        for dep in deps:
            dependents.setdefault(dep, []).append(package)
            in_degree.setdefault(dep, 0)

    ready = {package for package, degree in in_degree.items() if degree == 0}
    order = []

    while ready:
        package = min(ready)  # min, чтобы порядок был предсказуемым
        ready.remove(package)
        order.append(package)
        for child in dependents.get(package, []):
            in_degree[child] -= 1
            if in_degree[child] == 0:
                ready.add(child)

    # если в порядок попали не все пакеты, значит есть цикл
    if len(order) != len(in_degree):
        return []
    return order


def transitive_counts(graph: dict[str, set[str]]) -> dict[str, int]:
    """{пакет: число всех достижимых зависимостей}."""
    result = {}
    for package in graph:
        reachable = set()
        stack = list(graph[package])
        while stack:
            dep = stack.pop()
            if dep not in reachable:
                reachable.add(dep)
                stack.extend(graph.get(dep, set()))
        reachable.discard(package)  # при цикле пакет достигает сам себя
        result[package] = len(reachable)
    return result


# ============================================================
# Assert-тесты
# ============================================================

if __name__ == "__main__":
    G = {
        "app": {"lib", "utils"},
        "lib": {"utils"},
        "utils": set(),
    }

    assert leaf_packages(G) == {"app"}
    assert leaf_packages({}) == set()

    assert root_packages(G) == {"utils"}
    assert root_packages({}) == set()

    assert has_cycle(G) is False
    assert has_cycle({"a": {"b"}, "b": {"a"}}) is True
    assert has_cycle({"a": {"b"}, "b": {"c"}, "c": set()}) is False
    assert has_cycle({}) is False

    order = topo_order(G)
    assert order.index("utils") < order.index("lib") < order.index("app")
    assert topo_order({"a": {"b"}, "b": {"a"}}) == []
    assert topo_order({}) == []

    assert transitive_counts(G) == {"app": 2, "lib": 1, "utils": 0}
    assert transitive_counts({"a": {"b"}, "b": {"a"}}) == {"a": 1, "b": 1}
    assert transitive_counts({}) == {}

    print("p8_task9 (advanced): все assert-тесты пройдены.")
