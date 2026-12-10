import sys
from pathlib import Path
import pandas as pd
import sqlite3
from . import extract, transform, load, plotting

DATE_TODAY = pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d")

RIVER_PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = RIVER_PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = RIVER_PROJECT_ROOT / "data" / "processed"
EXAMPLE_DATA_DIR = RIVER_PROJECT_ROOT / "data" / "example"
OUTPUT_DIR = RIVER_PROJECT_ROOT / "outputs"

RIVERS = {
    'RHEIN': 'rhein',
    'ELBE': 'elbe',
    'DONAU': 'donau',
    'MOSEL': 'mosel',
    'OSTSEE': 'ostsee',
    'MAIN': 'main',
    'NORDSEE': 'nordsee',
    'ODER': 'oder',
    'WESER': 'weser'
    }


if __name__ == "__main__":
    # Extraction, simple transform and load.
    if "--extract-new-data" in sys.argv:
        if "--station-readings" in sys.argv:
            print('Extracting new station readings')
            # Extract
            for river_name_url in RIVERS.keys():
                raw_data_river = extract.extract_from_API(river_name_url)
                # Load
                load.save_raw(data=raw_data_river, name=f"{RIVERS[river_name_url]}_stations_raw_{DATE_TODAY}", out_dir=RAW_DATA_DIR)
        elif "--rivers-list" in sys.argv:
            print('Extracting new rivers list')
            # Extract
            water_list = extract.available_water_bodies_list()
            # Load
            load.save_raw(data=water_list, name=f"rivers_list_{DATE_TODAY}", out_dir=RAW_DATA_DIR)
        sys.exit()
    elif "--use-example-data" in sys.argv:
        # Transform raw data and Load to database
        print('Build db - EXAMPLE')
        db_path = PROCESSED_DATA_DIR / "example-rivers.db"
        load.create_database(db_path)

        print('Save transformed raw data to db - EXAMPLE')
        station_rows, daily_rows = transform.transform_raw_files(EXAMPLE_DATA_DIR)
        load.save_to_database(station_rows, daily_rows, db_path)

        print('Connect to db - EXAMPLE')
        db_connection = sqlite3.connect(db_path)
        df_stations = pd.read_sql_query("SELECT * FROM stations", db_connection)
        df_daily_levels = pd.read_sql_query("SELECT * FROM daily_levels", db_connection)
        db_connection.close() # Close connection after getting reads

        print('Adjusting datetime - EXAMPLE')
        df_daily_levels = transform.transform_to_datetime(df_daily_levels)

        print('Plotting - EXAMPLE')
        
        RIVERS_EXAMPLE = {'RHEIN': 'rhein'}
        EXAMPLE_OUTPUT_DIR = OUTPUT_DIR / "example"

        # Plot and save
        for river_name in RIVERS_EXAMPLE.keys():
            plotting.plot_map_and_stations(df_stations=df_stations, 
                                        df_daily_levels=df_daily_levels, 
                                        river_name=river_name,
                                        out_dir=EXAMPLE_OUTPUT_DIR)
    else:
        # Transform raw data and Load to database
        print('Build db')
        db_path = PROCESSED_DATA_DIR / "rivers.db"
        load.create_database(db_path)

        print('Save transformed raw data to db')
        station_rows, daily_rows = transform.transform_raw_files(RAW_DATA_DIR)
        load.save_to_database(station_rows, daily_rows, db_path)

        print('Connect to db')
        db_connection = sqlite3.connect(db_path)
        df_stations = pd.read_sql_query("SELECT * FROM stations", db_connection)
        df_daily_levels = pd.read_sql_query("SELECT * FROM daily_levels", db_connection)
        db_connection.close() # Close connection after getting reads

        print('Adjusting datetime')
        df_daily_levels = transform.transform_to_datetime(df_daily_levels)

        print('Plotting')
        # Plot and save
        for river_name in RIVERS.keys():
            plotting.plot_map_and_stations(df_stations=df_stations, 
                                        df_daily_levels=df_daily_levels, 
                                        river_name= river_name,
                                        out_dir=OUTPUT_DIR)

