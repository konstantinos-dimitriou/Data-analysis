import json
import pandas as pd


def transform_raw_files(raw_dir):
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