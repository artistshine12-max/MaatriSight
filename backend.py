import os
import time
from pathlib import Path
import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="MaatriSight Backend & WML Scoring Proxy")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent
WML_SCORING_URL = (
    "https://us-south.ml.cloud.ibm.com/ml/v4/deployments/"
    "01a25655-856b-777b-b945-31f548eab4f5/predictions?version=2021-05-01"
)
IBM_CLOUD_API_KEY = os.environ.get("3Idiu3unExLcERu6ljehtoLly6FP2YI3tGBbT9FSIwZf", "")

_token_cache = {"access_token": None, "expires_at": 0.0}


def get_iam_token() -> str:
    if not IBM_CLOUD_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="IBM_CLOUD_API_KEY environment variable is not set.",
        )
    now = time.time()
    if _token_cache["access_token"] and now < _token_cache["expires_at"] - 60:
        return _token_cache["access_token"]

    res = requests.post(
        "https://iam.cloud.ibm.com/identity/token",
        data={
            "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
            "apikey": IBM_CLOUD_API_KEY,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=15,
    )
    if not res.ok:
        raise HTTPException(status_code=502, detail=f"IAM token request failed: {res.text}")

    data = res.json()
    _token_cache["access_token"] = data["access_token"]
    _token_cache["expires_at"] = now + float(data.get("expires_in", 3600))
    return _token_cache["access_token"]


class PredictionInput(BaseModel):
    fields: list[str]
    values: list


@app.get("/")
def serve_frontend():
    html_path = BASE_DIR / "index.html"
    if not html_path.exists():
        raise HTTPException(status_code=404, detail="index.html not found next to backend.py")
    return FileResponse(html_path)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "api_key_configured": bool(IBM_CLOUD_API_KEY),
        "endpoint": WML_SCORING_URL,
    }


@app.post("/api/predict-mmr")
def predict_mmr(payload: PredictionInput):
    token = get_iam_token()
    wml_body = {
        "input_data": [
            {
                "fields": payload.fields,
                "values": [payload.values],
            }
        ]
    }

    resp = requests.post(
        WML_SCORING_URL,
        json=wml_body,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        timeout=20,
    )
    if not resp.ok:
        raise HTTPException(status_code=resp.status_code, detail=f"WML scoring error: {resp.text}")

    result = resp.json()
    try:
        raw_pred = result["predictions"][0]["values"][0][0]
        predicted_mmr = round(float(raw_pred), 1)
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=502, detail=f"Unexpected WML response format: {result}") from exc

    return {"predicted_mmr": predicted_mmr}