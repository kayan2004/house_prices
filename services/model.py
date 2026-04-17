
from functools import lru_cache

import joblib
import pandas as pd


MODEL_PATH = "model/best_pipeline.joblib"


@lru_cache(maxsize=1)
def load_model():
    return joblib.load(MODEL_PATH)


def predict_house_price(features: dict) -> float:
    model = load_model()
    payload = features.copy()
    payload["1stFlrSF"] = payload.pop("FirstFlrSF")
    frame = pd.DataFrame([payload])
    return float(model.predict(frame)[0])
