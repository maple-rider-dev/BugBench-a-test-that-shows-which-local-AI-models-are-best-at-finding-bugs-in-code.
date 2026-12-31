"""One behaviour check per sample. Each must fail on a planted bug."""

from datetime import datetime

import pytest


def s01(m):
    assert m.moving_average([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]
    assert m.moving_average([5], 1) == [5]
    assert m.moving_average([1], 2) == []


def s02(m):
    assert m.collect_tags(["a: 1", "skip"]) == {"a": "1"}
    assert m.collect_tags(["b: 2"]) == {"b": "2"}
    given = {"x": "0"}
    assert m.collect_tags(["c:3"], given) is given
    assert given == {"x": "0", "c": "3"}
    empty = {}
    assert m.collect_tags(["d:4"], empty) is empty


def s03(m):
    assert m.append_event("a") == ["a"]
    assert m.append_event("b") == ["b"]
    log = []
    assert m.append_event("c", log) is log
    assert m.replay([1, 2, 3], 2) == [2, 3]
    assert m.replay([1], 5) == [1]
    assert m.replay([], 2) == m.replay([1], 0) == []


def s04(m):
    assert [y for y in (1900, 2000, 2023, 2024, 2100) if m.is_leap(y)] == [2000, 2024]
    assert m.days_in_month(2024, 2) == 29
    assert [m.days_in_month(2023, i) for i in range(1, 13)] == [
        31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def s05(m):
    sessions = [m.Session("a", 0), m.Session("b", 1), m.Session("c", 95)]
    assert m.drop_expired(sessions, now=100, max_age=10) == 2
    assert [s.user for s in sessions] == ["c"]


def s06(m):
    inv = m.Inventory()
    inv.add("b", 2)
    inv.add("a", 1)
    inv.add("a", 4)
    inv.take("a", 5)
    assert inv.codes() == ["a", "b"]
    assert inv.purge_empty() == ["a"]
    assert inv.codes() == ["b"]
    with pytest.raises(LookupError):
        inv.take("b", 3)
    with pytest.raises(ValueError):
        inv.add("b", 0)
    with pytest.raises(ValueError):
        inv.take("b", -1)


def s07(m):
    assert m.scale_table(10, [1, 2, 3]) == {1: 10, 2: 20, 3: 30}


def s08(m):
    first = m.build_settings("dark", 2, ["git"])
    assert first == {"theme": "dark", "editor": {"tab_width": 2, "wrap": True},
                     "plugins": ["git"]}
    assert m.build_settings() == {
        "theme": "light", "editor": {"tab_width": 4, "wrap": True}, "plugins": []}


def s09(m):
    items = [1, 2, 2, 2, 5]
    assert [m.find_first(items, t) for t in (0, 1, 2, 3, 5, 9)] == [-1, 0, 1, -1, 4, -1]
    assert m.find_first([], 1) == -1
    assert m.contains(items, 5) and not m.contains(items, 4)


def s10(m):
    for size in range(8):
        items = [2 * i for i in range(size)]
        for target in range(-1, 2 * size + 1):
            assert m.insert_sorted(items, target) == sorted(items + [target])
    assert m.insert_position([1, 2, 2, 3], 2) == 1


def s11(m):
    assert m.chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
    assert m.page([1, 2, 3], 1, 2) == [1, 2]
    assert m.page([1, 2, 3], 2, 2) == [3]
    assert m.page([1, 2, 3], 3, 2) == m.page([], 1, 2) == []
    with pytest.raises(ValueError):
        m.page([1], 0, 1)
    with pytest.raises(ValueError):
        m.chunk([1], 0)


def s12(m):
    assert m.as_percentages([1, 3]) == [25.0, 75.0]
    assert m.as_percentages([0, 0]) == [0.0, 0.0]
    assert m.share_report("ab", (n for n in (1, 2))) == [("a", 33.3), ("b", 66.7)]


def s13(m):
    assert m.mean([1, 2]) == 1.5
    assert m.summarize({"Ada": [60, 61], "Bo": [59, 60]}) == {
        "Ada": (60.5, "pass"), "Bo": (59.5, "fail")}


def s14(m):
    assert m.request_options({"x": "1"}, 0) == {
        "retries": 0, "headers": {"accept": "json", "x": "1"}}
    assert m.request_options() == {"retries": 3, "headers": {"accept": "json"}}


def s15(m):
    assert m.merge_intervals([(5, 6), (1, 3), (2, 4)]) == [(1, 4), (5, 6)]
    assert m.merge_intervals([(1, 2), (2, 3)]) == [(1, 3)]
    assert m.total_covered([(0, 10), (2, 3)]) == 10


def s16(m):
    accounts = [m.Account("Ada", "admin"), m.Account("Bo", "guest")]
    assert m.with_role(accounts, "".join(["ad", "min"])) == ["Ada"]
    assert m.count_roles(accounts) == {"admin": 1, "guest": 1}


def s17(m):
    handlers = m.make_handlers(["info", "warn"])
    assert m.dispatch(handlers, "info", "hi") == "info: hi"
    assert m.dispatch(handlers, "warn", "hi") == "warn: hi"
    assert m.dispatch(handlers, "none", "hi") == "hi"


def s18(m):
    assert m.newest_first(["1.9.0", "1.10.0", "1.2.5"]) == ["1.10.0", "1.9.0", "1.2.5"]
    assert m.latest_release(["app 9.0", "app 10.0", "lib 11.0"], "app") == "10.0"
    assert m.latest_release([], "app") is None


def s19(m):
    assert m.count_long_words("a tree and a house", 4) == 2
    assert m.count_long_words("", 1) == 0


def s20(m):
    assert m.parse_duration("1h30m") == 5400
    assert m.parse_duration("45s") == 45
    for text in ("", "5", "h", "5x", "1h2", "-5s"):
        with pytest.raises(ValueError):
            m.parse_duration(text)


def s21(m):
    assert m.load_limits({"retries": 0, "timeout": 9}) == {
        "timeout": 9, "retries": 0, "delay": 2}
    with pytest.raises(KeyError):
        m.read_limit({}, "other")


def s22(m):
    graph = {"a": ["b", "c"], "b": ["d"], "c": ["e"], "d": ["e"], "e": ["a"]}
    assert m.shortest_path(graph, "a", "e") == ["a", "c", "e"]
    assert m.shortest_path(graph, "a", "a") == ["a"]
    assert m.shortest_path(graph, "a", "z") is None


def s23(m):
    first, second = m.Cart("Ada"), m.Cart("Bo")
    first.add("pen", 2, 3)
    assert second.total() == 0
    assert first.summary() == "Ada: 1 lines, 6"


def s24(m):
    assert m.split_bill(1000, 3) == [334, 333, 333]
    assert m.split_bill(900, 3) == [300, 300, 300]
    assert m.format_shares([305, 7]) == ["3.05", "0.07"]


def s25(m):
    assert m.merge_sorted([1, 4], [2, 3, 5]) == [1, 2, 3, 4, 5]
    for items in ([], [1], [3, 1, 2], [2, 2, 1, 5, 0, -1]):
        original = list(items)
        assert m.merge_sort(items) == sorted(items)
        assert items == original


def s26(m):
    cache = m.RecentCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1
    cache.put("c", 3)
    assert cache.keys() == ["a", "c"]
    assert cache.get("b", 0) == 0


def s27(m):
    root = "/data/uploads"
    assert m.resolve_upload(root, "a/../b.txt") == "/data/uploads/b.txt"
    assert m.resolve_upload(root, ".") == root
    assert m.resolve_all(root, ["ok", "../../etc/passwd", "/etc", "../uploads-old/x"]) == [
        "/data/uploads/ok"]


def s28(m):
    assert m.hours_between(datetime(2024, 1, 1), datetime(2024, 1, 2, 6)) == 30
    assert m.parking_fee("2024-05-01 13:30", "2024-05-01 15:00", 2) == 3


def s29(m):
    assert list(m.flatten([1, (2, [3]), []])) == [1, 2, 3]
    assert m.unique_nested(["b", ["a", "b"], ("c", "a")]) == ["b", "a", "c"]


def s30(m):
    assert m.subsets_with_sum([1, 2, 3], 3) == [[1, 2], [3]]
    assert m.subsets_with_sum([5], 3) == []
