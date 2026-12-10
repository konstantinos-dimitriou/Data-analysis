import sys
from pathlib import Path
import pandas as pd
import sqlite3


#from . import extract, transform, load, analysis, plotting
from . import extract, transform, load, plotting

DATE_TODAY = pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d")

RIVER_PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = RIVER_PROJECT_ROOT / "data" / "raw" / f"{DATE_TODAY}"
PROCESSED_DATA_DIR = RIVER_PROJECT_ROOT / "data" / "processed"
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
#RIVERS = {'RHEIN': 'rhein'} # For debugging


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

        # Explore
        #print(df_stations.describe())
        #print(df_stations.info())

        #print(df_daily_levels.describe())
        #print(df_daily_levels.info())
        #print('#################################################################################')
        #print(df_daily_levels.iloc[0])
        #print(df_daily_levels[['uuid'=='e020e651-e422-46d3-ae28-34887c5a4a8e']])
        #print(123123123123123123123)
        #print(df_daily_levels.loc[df_daily_levels['uuid'] == 'e020e651-e422-46d3-ae28-34887c5a4a8e'])


        #extract.available_water_bodies()
        # Use older data
        #df = load.read_processed(name='example_rhein_stations', in_dir = PROCESSED_DATA_DIR)
        #print(df.head(n=5))
        #rivers = load.read_processed(name='example_rhein_stations', in_dir = DATA_DIR)
        #print(rivers)
        # Plot
        #RIVER_NAME = 'RHEIN'
        #plotting.plot_map_and_stations(df=df, river_name= RIVER_NAME)




