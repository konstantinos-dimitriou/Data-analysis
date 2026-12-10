import json

from src import transform


def run_transform(tmp_path, readings):
    raw = {
        "river": "magic_river",
        "retrieved_at": "2026-04-01T12:00:00+02:00",
        "stations": [{"uuid": "magic-1", "longname": "MAGIC",
                      "past_station_readings": readings}],
    }
    path = tmp_path / "magic_stations_raw_test.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    return transform.transform_raw_files(tmp_path)


def test_days_follow_german_time(tmp_path):
    # Clocks change in Germany on 29 March 2026
    _, daily_rows = run_transform(tmp_path, [
        {"timestamp": "2026-03-28T23:30:00+00:00", "value": 10},  # 29th, 00:30
        {"timestamp": "2026-03-29T21:30:00+00:00", "value": 20},  # 29th, 23:30
        {"timestamp": "2026-03-29T22:30:00+00:00", "value": 30},  # 30th, 00:30
    ])

    result = [(r["date"], r["average"], r["n_readings"]) for r in daily_rows]
    assert result == [("2026-03-29", 15.0, 2), ("2026-03-30", 30.0, 1)]


def test_station_without_readings(tmp_path):
    station_rows, daily_rows = run_transform(tmp_path, [])

    assert len(station_rows) == 1
    assert daily_rows == []