import os
import pandas as pd
import json
import sqlite3
from contextlib import closing

def create_database(db_path):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as con, con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS stations (
                uuid TEXT PRIMARY KEY,
                river TEXT,
                longname TEXT,
                longitude REAL,
                latitude REAL
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS daily_levels (
                uuid TEXT REFERENCES stations (uuid),
                date TEXT,
                average REAL,
                n_readings INTEGER,
                retrieved_at TEXT,
                PRIMARY KEY (uuid, date)
            )
        """)


def save_to_database(station_rows, daily_rows, db_path):
    with closing(sqlite3.connect(db_path)) as con, con:
        con.executemany("""
            INSERT OR REPLACE INTO stations (
                uuid, river, longname, longitude, latitude
            )
            VALUES (:uuid, :river, :longname, :longitude, :latitude)
        """, station_rows)

        # Only overwrite a day if the new data is at least as complete
        con.executemany("""
            INSERT INTO daily_levels (
                uuid, date, average, n_readings, retrieved_at
            )
            VALUES (:uuid, :date, :average, :n_readings, :retrieved_at)
            ON CONFLICT (uuid, date) DO UPDATE SET
                average = excluded.average,
                n_readings = excluded.n_readings,
                retrieved_at = excluded.retrieved_at
            WHERE excluded.n_readings >= daily_levels.n_readings
        """, daily_rows)



def create_database_old(db_path):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as con, con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS stations (
                uuid TEXT, river TEXT, longname TEXT,
                longitude REAL, latitude REAL, water_level REAL,
                "31_day_mean" REAL, "31_day_std" REAL,
                retrieved_at INTEGER,
                PRIMARY KEY (uuid, retrieved_at)
            )
        """)
        # Entries are saved by the PRIMARY KEY (uuid, retrieved_at)
        # So new entries are written in once the date retrieved at changes.


def save_to_database_old(rows, db_path):
    with closing(sqlite3.connect(db_path)) as con, con:
        con.executemany("""
            INSERT OR REPLACE INTO stations VALUES (
                :uuid, :river, :longname, :longitude, :latitude,
                :water_level, :31_day_mean, :31_day_std, :retrieved_at
            )
        """, rows)


def save_raw(data, name, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    #path = os.path.join(out_dir, name)
    path = os.path.join(out_dir, f"{name}.json")
    if isinstance(data, pd.DataFrame):
        data.to_json(path, orient="records", indent=4)
    else:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
    #df.to_json(f'{path}.json', orient='records', indent=4)
    return path


def read_processed(name, in_dir):
    return pd.read_json(os.path.join(in_dir, f"{name}.json"))

