import matplotlib.pyplot as plt
from mpl_toolkits.basemap import Basemap
import os


def plot_map_and_stations(df_stations, df_daily_levels, river_name, out_dir):
    os.makedirs(out_dir, exist_ok=True)

    df_stations = df_stations[df_stations['river'] == river_name]
    df_daily_levels = df_daily_levels[df_daily_levels['uuid'].isin(df_stations['uuid'])]

    # Latest day in the database vs. the mean of all earlier days
    latest_date = df_daily_levels['date'].max()
    current = df_daily_levels.loc[df_daily_levels['date'] == latest_date, ['uuid', 'average']]
    past_mean = (
        df_daily_levels[df_daily_levels['date'] < latest_date]
        .groupby('uuid', as_index=False)['average'].mean()
        .rename(columns={'average': 'past_mean'})
    )
    df = (
        df_stations.merge(current, on='uuid')
        .merge(past_mean, on='uuid')
        .dropna(subset=['longitude', 'latitude'])
    )
    if df.empty:
        print(f"Not enough data to plot {river_name}")
        return
    df['water_level_difference'] = df['average'] - df['past_mean']

    fig, ax = plt.subplots(figsize=(8, 12))
    padding = 1.5
    m = Basemap(
        llcrnrlon=df['longitude'].min() - padding,
        llcrnrlat=df['latitude'].min() - padding,
        urcrnrlon=df['longitude'].max() + padding,
        urcrnrlat=df['latitude'].max() + padding,
        resolution='i',
        projection='cass',
        lat_0=39.5,
        lon_0=0.,
        ax=ax
    )

    x, y = m(df['longitude'].to_numpy(), df['latitude'].to_numpy())
    # Symmetric colour scale around zero
    max_diff = df['water_level_difference'].abs().max()
    scatter = m.scatter(
        x, y,
        c=df['water_level_difference'],
        cmap='jet',
        vmin=-max_diff,
        vmax=max_diff,
        s=15,
        marker='o',
        zorder=5
    )
    m.shadedrelief()
    m.drawcoastlines(color="#444444", linewidth=0.8)
    m.drawcountries(color="#222222", linewidth=1.2)

    fig.colorbar(scatter, ax=ax, label='Deviation from historical mean (cm)')
    ax.set_title(f"{river_name} Stations, {latest_date.date()}")
    fig.savefig(out_dir / f"{river_name}_{latest_date.date()}.png")
    plt.close(fig)

