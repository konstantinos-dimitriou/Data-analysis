#import matplotlib as plt
import matplotlib.pyplot as plt
from mpl_toolkits.basemap import Basemap


def plot_map_and_stations(df, river_name):
    # Plot
    fig, ax = plt.subplots(figsize=(16, 12))
    # Build map around river
    padding = 1.5
    df['water_level_difference'] = df['water_level'] - df['31_day_mean']
    m = Basemap(
        #projection="merc",
        llcrnrlon=df['longitude'].min() - padding,
        llcrnrlat=df['latitude'].min() - padding,
        urcrnrlon=df['longitude'].max() + padding,
        urcrnrlat=df['latitude'].max() + padding,
        #resolution="i",  # 'c' (crude), 'l' (low), 'i' (intermediate), 'h' (high), 'f' (full)
        #ax=ax,
        resolution='i', 
        projection='cass', 
        lat_0 = 39.5, 
        lon_0 = 0.
    )

    x, y = m(df['longitude'], df['latitude'])
    # Symmetric colour scale around zero
    max_diff = df['water_level_difference'].abs().max()
    #m.scatter(x,y,5,marker='o',color='r')
    scatter = m.scatter(
        x, y,
        c=df['water_level_difference'],
        #cmap='RdBu',
        cmap='jet',
        vmin=-max_diff,
        vmax=max_diff,
        s=15,
        marker='o'
    )
    m.shadedrelief()
    m.drawcoastlines(color="#444444", linewidth=0.8)
    m.drawcountries(color="#222222", linewidth=1.2)

    plt.colorbar(
        scatter,
        ax=ax,
        label='Water level deviation from monthly average'
    )

    plt.title(f"{river_name} Stations")
    plt.savefig(f"{river_name}.png")
    plt.show()

# Plan
# 1. Get json data ✅
# 2. Parse through data: ✅
    # 2.1 For each station save location(longitude, latitude), current water level (value) ✅
# 3. Mark each location on map.
    # 3.1 Build map ✅
    # 3.2 Locate stations on map ✅
# 4. Plot lines between stations (?).
# 5. Add colour indicator for water level. (compare to monthly average)