from pathlib import Path
import pandas as pd


#from . import extract, transform, load, analysis, plotting
from . import extract, load, plotting

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

df = load.read_processed()