import requests
import pandas as pd
import time

# Total number of API requests = 37.
# 1 for initial request, and 1 for the history of each of 36 stations

def extract_from_API(river_name_url='RHEIN'):
    base_url = "https://www.pegelonline.wsv.de/webservices/rest-api/v2"

    url_river = (
        f"{base_url}/stations.json?waters={river_name_url}"
        "&includeTimeseries=true"
        "&includeCurrentMeasurement=true"
        "&includeCharacteristicValues=true"
    )

    print(f'Extracting river stations and base info for: {river_name_url}')

    response = requests.get(url_river)
    stations = response.json()

    print(f'Extracting individual station readings for: {river_name_url}')

    for station in stations:
        station_uuid = station['uuid']

        url_history = (
            f"{base_url}/stations/{station_uuid}/W/measurements.json?start=P31D"
        )
        response = requests.get(url_history, timeout=30)
        if response.ok:
            station['past_station_readings'] = response.json()
        else:
            print(f"No readings for {station['longname']}: {response.status_code}")
            station['past_station_readings'] = []
        #response = requests.get(url_history)
        #station['Past_station_readings'] = response.json()

        time.sleep(0.2)

    return {
        'river': river_name_url,
        'retrieved_at': pd.Timestamp.now(tz='Europe/Berlin').isoformat(),
        'stations': stations
    }


"""
def extract_from_API_OLD(river_name_url='RHEIN'):
    #river_name = 'RHEIN'

    base_url = "https://www.pegelonline.wsv.de/webservices/rest-api/v2"

    url_river = (
        f"{base_url}/stations.json?waters={river_name_url}"
        "&includeTimeseries=true"
        "&includeCurrentMeasurement=true"
        "&includeCharacteristicValues=true"
    )

    print(f'Extracting river stations and base info for: {river_name_url}')

    initial_response = requests.get(url_river)

    df = pd.DataFrame(initial_response.json())

    # Save raw data

    #return df

    # Transform / Filter
    df = df[['uuid','longname', 'longitude', 'latitude', 'timeseries']]
    df['water_level'] = df['timeseries'].apply(
        lambda x: x[0]['currentMeasurement']['value']
    )
    df = df.drop(columns=['timeseries'])
    ###


    #station_uuid = 'e020e651-e422-46d3-ae28-34887c5a4a8e'
    #url_history = (f"{base_url}/stations/{station_uuid}/W/measurements.json?start=P31D")
    #response = requests.get(url_history)
    #temp_df = pd.DataFrame(response.json())
    #print(f'returning one station readings full: {station_uuid}')
    #return temp_df # early cut off for testing
    #return df # early cut off for testing
    
    print(f'Extracting individual station readings for: {river_name_url}')
    for station_uuid in df['uuid']:
        #print('New API request')
        # Historical measurements for an individual station:
        url_history = (f"{base_url}/stations/{station_uuid}/W/measurements.json?start=P31D")
        response = requests.get(url_history)
        temp_df = pd.DataFrame(response.json())
        # Save raw data.
        # append to existing .json by date.
        df.loc[df['uuid'] == station_uuid, 'Past_station_readings'] = temp_df


        # Transform
        #temp_31_day_mean = temp_df.value.mean()
        #temp_31_day_std = temp_df.value.std()

        # Add 31 day mean and standard deviation to main dataframe
        #df.loc[df['uuid'] == station_uuid, '31_day_mean'] = temp_31_day_mean
        #df.loc[df['uuid'] == station_uuid, '31_day_std'] = temp_31_day_std
        time.sleep(0.2) # Wait .5 s before sending next API request.

    df['retrieved_at'] = pd.Timestamp.now(tz='Europe/Berlin')
    return df
"""

def available_water_bodies_list():
    base_url = "https://www.pegelonline.wsv.de/webservices/rest-api/v2"
    waters_url = f"{base_url}/waters.json"
    response = requests.get(waters_url)
    response.raise_for_status()

    waters_list = response.json()
    return waters_list
