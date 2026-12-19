import pytest

from ippt.scoring.points import age_group, station_points


def test_zero_reps_zero_points():
    r = station_points("push_up", 22, 0)
    assert r.points == 0 and r.reps_to_next is not None


def test_above_top_row_is_max_and_no_next():
    r = station_points("push_up", 22, 75)
    assert r.points == 25 and r.reps_to_next is None


@pytest.mark.parametrize(
    ("station", "age", "reps", "points"),
    [("push_up", 20, 15, 1), ("push_up", 20, 60, 25), ("push_up", 60, 40, 25), ("sit_up", 21, 40, 20)],
)
def test_table_rows(station, age, reps, points):
    assert station_points(station, age, reps).points == points


def test_reps_to_next_is_distance_to_next_point():
    r = station_points("push_up", 20, 26)  # 15 points at 26 and 27; 16 at 28
    assert (r.points, r.reps_to_next) == (15, 2)


def test_age_group_edges():
    assert age_group(18) == age_group(21) == 0
    assert age_group(22) == 1
    assert age_group(60) == age_group(61) == age_group(70)  # oldest group covers everyone above
    with pytest.raises(ValueError):
        age_group(17)


def test_tables_carry_provenance():
    from ippt.scoring.points import load_table

    for station in ("push_up", "sit_up"):
        t = load_table(station)
        assert t["source_url"] and t["retrieved"] and t["verified"] is False
