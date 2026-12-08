import requests
import pandas as pd
import time

# Total number of API requests = 37.
# 1 for initial request, and 1 for the history of each of 36 stations

def extract_from_API():
    river_name = 'RHEIN'

    base_url = "https://www.pegelonline.wsv.de/webservices/rest-api/v2"

    url_river = (
        f"{base_url}/stations.json?waters={river_name}"
        "&includeTimeseries=true"
        "&includeCurrentMeasurement=true"
        "&includeCharacteristicValues=true"
    )
    initial_response = requests.get(url_river)

    df = pd.DataFrame(initial_response.json())
    df = df[['uuid','longname', 'longitude', 'latitude', 'timeseries']]
    df['water_level'] = df['timeseries'].apply(
        lambda x: x[0]['currentMeasurement']['value']
    )
    df = df.drop(columns=['timeseries'])

    for station_uuid in df['uuid']:
        print('New API request')
        # Historical measurements for an individual station:
        url_history = (f"{base_url}/stations/{station_uuid}/W/measurements.json?start=P31D")
        response = requests.get(url_history)
        temp_df = pd.DataFrame(response.json())
        temp_31_day_mean = temp_df.value.mean()
        temp_31_day_std = temp_df.value.std()

        df.loc[df['uuid'] == station_uuid, '31_day_mean'] = temp_31_day_mean
        df.loc[df['uuid'] == station_uuid, '31_day_std'] = temp_31_day_std

        df['retrieved_at'] = pd.Timestamp.now(tz='Europe/Berlin')
        time.sleep(0.5) # Wait .5 s before sending next API request.