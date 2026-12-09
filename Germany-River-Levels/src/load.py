import os
import pandas as pd
import json

def save_processed(data, name, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    #path = os.path.join(out_dir, name)
    path = os.path.join(out_dir, f"{name}.json")
    if isinstance(data, pd.DataFrame):
        data.to_json(path, orient="records", indent=4)
    else:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
            print('Saved river list')
    #df.to_json(f'{path}.json', orient='records', indent=4)
    return path


def read_processed(name, in_dir):
    return pd.read_json(os.path.join(in_dir, f"{name}.json"))

