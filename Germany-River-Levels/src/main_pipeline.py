import sys
from pathlib import Path
import pandas as pd


#from . import extract, transform, load, analysis, plotting
from . import extract, transform, load, plotting

DATE_TODAY = pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d")

RIVER_PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = RIVER_PROJECT_ROOT / "data" / "raw" / f"{DATE_TODAY}"
PROCESSED_DATA_DIR = RIVER_PROJECT_ROOT / "data" / "processed"


RIVERS = {
    'RHEIN': 'rhein',
    'ELBE': 'elbe',
    'DONAU': 'donau',
    'MOSEL': 'mosel',
    'BODENSEE': 'bodensee',
    'OSTSEE': 'ostsee'
    }
RIVERS = {'RHEIN': 'rhein'} # For debugging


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
        db_path = PROCESSED_DATA_DIR / "rivers.db"
        load.create_database(db_path)
        load.save_to_database(transform.transform_raw_files(RAW_DATA_DIR), db_path)


        #extract.available_water_bodies()
        # Use older data
        #df = load.read_processed(name='example_rhein_stations', in_dir = PROCESSED_DATA_DIR)
        #print(df.head(n=5))
        #rivers = load.read_processed(name='example_rhein_stations', in_dir = DATA_DIR)
        #print(rivers)
        # Plot
        #RIVER_NAME = 'RHEIN'
        #plotting.plot_map_and_stations(df=df, river_name= RIVER_NAME)




