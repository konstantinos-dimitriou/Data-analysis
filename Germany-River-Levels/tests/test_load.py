import json
import sqlite3
from contextlib import closing
from datetime import date, timedelta

from src import load, transform


def write_raw_file(folder, first_day, n_days, value):
    """Create a raw file for a made-up river with one reading per day."""
    folder.mkdir()
    readings = [
        {"timestamp": f"{first_day + timedelta(days=i)}T12:00:00+01:00", "value": value}
        for i in range(n_days)
    ]
    raw = {
        "river": "magic_river",
        "retrieved_at": "2025-04-01T12:00:00+02:00",
        "stations": [{"uuid": "magic-1", "longname": "MAGIC",
                      "past_station_readings": readings}],
    }
    path = folder / "magic_stations_raw_test.json"
    path.write_text(json.dumps(raw), encoding="utf-8")


def load_folder(folder, db_path):
    station_rows, daily_rows = transform.transform_raw_files(folder)
    load.save_to_database(station_rows, daily_rows, db_path)


def query(db_path, sql):
    with closing(sqlite3.connect(db_path)) as con:
        return con.execute(sql).fetchall()


def test_overlapping_update_gives_70_days(tmp_path):
    db_path = tmp_path / "test.db"
    load.create_database(db_path)
    start = date(2025, 1, 1)
    write_raw_file(tmp_path / "old", start, 50, value=100)
    write_raw_file(tmp_path / "new", start + timedelta(days=40), 30, value=200)

    load_folder(tmp_path / "old", db_path)
    assert query(db_path, "SELECT COUNT(*) FROM daily_levels") == [(50,)]

    load_folder(tmp_path / "new", db_path)
    assert query(db_path, "SELECT COUNT(*) FROM daily_levels") == [(70,)]
    # The 10 overlapping days now hold the new values
    assert query(db_path, "SELECT COUNT(*) FROM daily_levels WHERE average = 200") == [(30,)]
    assert query(db_path, "SELECT COUNT(*) FROM stations") == [(1,)]


def test_only_more_complete_days_overwrite(tmp_path):
    db_path = tmp_path / "test.db"
    load.create_database(db_path)

    def save(average, n_readings):
        row = {"uuid": "magic-1", "date": "2025-01-01", "average": average,
               "n_readings": n_readings, "retrieved_at": "2025-01-02T12:00:00+01:00"}
        load.save_to_database([], [row], db_path)
        return query(db_path, "SELECT average, n_readings FROM daily_levels")

    assert save(100, 50) == [(100, 50)]
    assert save(200, 10) == [(100, 50)]  # partial day is ignored
    assert save(300, 96) == [(300, 96)]  # fuller day wins
    assert save(300, 96) == [(300, 96)]  # loading twice changes nothing