import json
import os
import pandas as pd


def transform_raw_files(raw_dir):
    station_rows = []
    daily_rows = []
    for path in sorted(raw_dir.rglob("*_stations_raw_*.json")):
        with open(path, encoding="utf-8") as file:
            raw = json.load(file)

        for station in raw["stations"]:
            station_rows.append({
                "uuid": station["uuid"],
                "river": raw["river"],
                "longname": station["longname"],
                "longitude": station.get("longitude"),
                "latitude": station.get("latitude"),
            })

            readings = pd.DataFrame(station.get("past_station_readings", []))
            if readings.empty:
                print(f"No readings for {station['longname']}")
                continue

            # Calendar day in German local time
            timestamps = pd.to_datetime(readings["timestamp"], utc=True)
            readings["date"] = timestamps.dt.tz_convert("Europe/Berlin").dt.strftime("%Y-%m-%d")

            daily = readings.groupby("date")["value"].agg(["mean", "count"])
            for date, day in daily.iterrows():
                daily_rows.append({
                    "uuid": station["uuid"],
                    "date": date,
                    "average": float(day["mean"]),
                    "n_readings": int(day["count"]),
                    "retrieved_at": raw["retrieved_at"],
                })
    return station_rows, daily_rows


def transform_to_datetime(df_daily_levels):
    df_daily_levels["retrieved_at"] = pd.to_datetime(df_daily_levels["retrieved_at"],
                                                            utc=True,
                                                            format="ISO8601"
                                                            ).dt.tz_convert("Europe/Berlin")
    df_daily_levels["date"] = pd.to_datetime(df_daily_levels["date"], format="%Y-%m-%d")

    return df_daily_levels







def transform_raw_files_old(raw_dir):
    rows = []
    for path in sorted(raw_dir.rglob("*_stations_raw_*.json")):
        with open(path, encoding="utf-8") as file:
            raw = json.load(file)

        for station in raw["stations"]:
            # Pick the water level series explicitly
            water = next((t for t in station["timeseries"] if t["shortname"] == "W"), {})
            current = water.get("currentMeasurement")
            if not current:
                print(f"Skipping {station['longname']}: no current water level")
                continue

            values = pd.Series(
                [r["value"] for r in station.get("past_station_readings", [])],
                dtype=float,
            )
            rows.append({
                "uuid": station["uuid"],
                "river": raw["river"],
                "longname": station["longname"],
                "longitude": station.get("longitude"),
                "latitude": station.get("latitude"),
                "water_level": current["value"],
                "31_day_mean": values.mean(),
                "31_day_std": values.std(),
                "retrieved_at": pd.Timestamp(current["timestamp"]).value // 1_000_000,
            })
    return rows