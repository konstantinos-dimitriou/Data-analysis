# Germany-River-Levels

This project collects water-level data for German rivers, as well as some lake and sea stations. It builds up a history of daily averages in a local SQLite database and maps how each station's latest value compares with its past mean.

## How It Works

1. **Extract:** fetch the station list and the last 31 days of readings from the API, saved as one raw JSON file per water body.
2. **Transform:** average the readings per station and calendar day (German local time).
3. **Load:** store the results in SQLite. Overlapping fetches don't create duplicates, and a partial day never overwrites a more complete one.
4. **Plot:** map the difference between the latest day and the mean of all earlier days (in cm).

The history grows with each fetch. To avoid gaps, fetch at least every 30 days.

## Sample Plots

<table>
  <tr>
    <td><img src="sample_plots/RHEIN_2026-12-10.png" alt="Rhine readings" width="300"></td>
    <td><img src="sample_plots/ELBE_2026-12-10.png" alt="Elbe readings" width="300"></td>
    <td><img src="sample_plots/OSTSEE_2026-12-10.png" alt="Baltic Sea readings" width="300"></td>
  </tr>
</table>

More plots can be found in the `sample_plots` folder.


## Project Structure

```
Germany-River-Levels/
├── src/
│   ├── extract.py          — call the PEGELONLINE API
│   ├── transform.py        — compute daily averages from the raw files
│   ├── load.py             — save raw JSON files and write to the database
│   ├── plotting.py         — plot stations and maps
│   └── main_pipeline.py    — paths, water bodies and run order
├── tests/                  — tests for extract, transform and load
├── data/
│   ├── example/            — example data for testing
│   ├── raw/                — API responses, one folder per day (not in Git)
│   └── processed/          — rivers.db (not in Git)
├── outputs/                — maps produced by the pipeline
├── sample_plots/           — example maps
├── environment.yml         — mamba/conda environment
└── pyproject.toml          — pytest configuration
```

## Requirements

The environment can be set up using either Conda or pip.

**Conda:**

```bash
conda env create -f environment.yml
conda activate Germany-River-Levels
```

**Pip:**

```bash
pip install requests pandas matplotlib basemap pytest
```

Note that for this project we use Python 3.13 as Basemap does not support 3.14 yet.

## Run

Run all commands from the `Germany-River-Levels` folder.

Fetch new station readings:

```bash
python -m src.main_pipeline --extract-new-data --station-readings
```

Build or update the database and create the maps:

```bash
python -m src.main_pipeline
```

Fetch the list of available water bodies:

```bash
python -m src.main_pipeline --extract-new-data --rivers-list
```

The water bodies to process are set in `RIVERS` in `main_pipeline.py`.

### Run with Example Data

You can test the pipeline without making any requests to the PEGELONLINE REST API by using the included example data:

```bash
python -m src.main_pipeline --use-example-data
```

## Test
Run from the `Germany-River-Levels` folder:

```bash
pytest -v
```

One test calls the real API for every station and is skipped by default. To run it (macOS/Linux):

```bash
RUN_LIVE=1 pytest -v -s tests/test_extract.py
```

## Data Source

Water-level data comes from [PEGELONLINE](https://www.pegelonline.wsv.de/) of the German Federal Waterways and Shipping Administration (WSV), retrieved through its [REST API](https://www.pegelonline.wsv.de/webservices/rest-api/v2/).

The data is available under the [Data licence Germany – Zero – Version 2.0](https://www.govdata.de/dl-de/zero-2-0). It consists of unchecked raw values, provided without any guarantee of accuracy or completeness. This project is not affiliated with or endorsed by the WSV.

## License

The code in this project is licensed under the MIT License.