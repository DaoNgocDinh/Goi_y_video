import json
import pandas as pd
import numpy as np
from sklearn.preprocessing import OneHotEncoder

with open(r"d:\HocTap\HocMay\CuoiKy\testT\data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

def bb (data):
    df = pd.DataFrame(data)
    encoder = OneHotEncoder(sparse_output=False)
    genre_encoded = encoder.fit_transform(np.array(df["genre"]).reshape(-1, 1))
    return genre_encoded
