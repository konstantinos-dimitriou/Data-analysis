import sys
from pathlib import Path
import pandas as pd


#from . import extract, transform, load, analysis, plotting
from . import extract, load, plotting

RIVER_PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = RIVER_PROJECT_ROOT / "data"

#RIVERS = {'RHEIN': 'rhein'}
RIVERS = {
    'RHEIN': 'rhein',
    'ELBE': 'elbe',
    'DONAU': 'donau',
    'MOSEL': 'mosel',
    'BODENSEE': 'bodensee',
    'OSTSEE': 'ostsee'
    }

if __name__ == "__main__":
    # Extraction, simple transform and load.
    if "--extract-new-data=true" in sys.argv:
        if "--station-readings" in sys.argv:
            print('Extracting new station readings')
            # Extract
            for river_name_url in RIVERS.keys():
                df = extract.extract_from_API(river_name_url)
                # Load
                date_today = pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d")
                load.save_processed(data=df, name=f"{RIVERS[river_name_url]}_stations_{date_today}", out_dir=DATA_DIR)
        elif "--rivers" in sys.argv:
            print('Extracting new river list')
            water_list = extract.available_water_bodies_list()
            date_today = pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d")
            load.save_processed(data=water_list, name=f"river_list_{date_today}", out_dir=DATA_DIR)
        sys.exit()
    else:
        #extract.available_water_bodies()
        # Use older data
        df = load.read_processed(name='example_rhein_stations', in_dir = DATA_DIR)
        #print(df.head(n=5))
        #rivers = load.read_processed(name='example_rhein_stations', in_dir = DATA_DIR)
        #print(rivers)
        # Plot
        RIVER_NAME = 'RHEIN'
        plotting.plot_map_and_stations(df=df, river_name= RIVER_NAME)




