import copy

from ch06.merge import deep_merge


def test_keys_from_both_sides_are_kept():
    assert deep_merge({"a": 1}, {"b": 2}) == {"a": 1, "b": 2}


def test_override_wins_for_plain_values():
    assert deep_merge({"a": 1, "b": 2}, {"b": 3}) == {"a": 1, "b": 3}


def test_nested_dicts_are_merged():
    base = {"db": {"host": "localhost", "port": 5432}, "debug": False}
    override = {"db": {"host": "prod"}, "debug": True}

    assert deep_merge(base, override) == {"db": {"host": "prod", "port": 5432}, "debug": True}


def test_merges_at_any_depth():
    base = {"a": {"b": {"c": 1, "d": 2}}}
    override = {"a": {"b": {"d": 3, "e": 4}}}

    assert deep_merge(base, override) == {"a": {"b": {"c": 1, "d": 3, "e": 4}}}


def test_dict_replaces_plain_value_and_the_reverse():
    assert deep_merge({"a": 1}, {"a": {"x": 1}}) == {"a": {"x": 1}}
    assert deep_merge({"a": {"x": 1}}, {"a": None}) == {"a": None}


def test_lists_are_replaced_not_joined():
    assert deep_merge({"hosts": ["a", "b"]}, {"hosts": ["c"]}) == {"hosts": ["c"]}


def test_empty_inputs():
    assert deep_merge({}, {}) == {}
    assert deep_merge({"a": 1}, {}) == {"a": 1}
    assert deep_merge({}, {"a": 1}) == {"a": 1}


def test_key_order_is_base_first_then_new_keys():
    merged = deep_merge({"b": 1, "a": 2}, {"c": 3, "a": 4})

    assert list(merged) == ["b", "a", "c"]


def test_inputs_are_not_modified():
    base = {"db": {"host": "localhost", "ports": [1, 2]}, "debug": False}
    override = {"db": {"host": "prod", "opts": {"ssl": True}}}
    base_before = copy.deepcopy(base)
    override_before = copy.deepcopy(override)

    deep_merge(base, override)

    assert base == base_before
    assert override == override_before


def test_result_is_a_new_dict():
    base = {"a": 1}

    assert deep_merge(base, {}) is not base


def test_result_shares_no_mutable_state_with_the_inputs():
    base = {"db": {"ports": [1, 2]}, "only_base": {"x": 1}}
    override = {"db": {"opts": {"ssl": True}}, "only_override": {"tags": ["a"]}}
    base_before = copy.deepcopy(base)
    override_before = copy.deepcopy(override)

    merged = deep_merge(base, override)
    merged["db"]["ports"].append(3)
    merged["db"]["opts"]["ssl"] = False
    merged["only_base"]["x"] = 99
    merged["only_override"]["tags"].append("b")

    assert base == base_before
    assert override == override_before
