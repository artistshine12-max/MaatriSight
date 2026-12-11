# MaatriSight — SDG 3.1 Maternal Mortality Rate Prediction Intelligence Model

**MaatriSight** is a Maternal Health Intelligence and Policy Simulation platform designed to track **UN Sustainable Development Goal (SDG) 3.1** progress (reducing the global Maternal Mortality Ratio to less than 70 per 100,000 live births by 2030). Powered by a trained **MMR regression model** hosted on **IBM Watson Machine Learning (WML) / watsonx.ai**, a **FastAPI** backend proxy, and an interactive **HTML/CSS/JavaScript** dashboard, it supports baseline risk triage, What-If policy simulation, and guideline-grounded action briefs.

 
 Core Problem Statement: 
 ---
The Sustainable Development Goal 3.1 aims to reduce the global maternal mortality ratio to less than 70 per 100,000 live births by 2030. Monitoring progress towards this goal requires analyzing country-wise data on maternal mortality and associated health indicators such as antenatal care coverage, births attended by skilled personnel, adolescent birth rates, and healthcare expenditures. Despite global efforts, maternal health outcomes vary drastically between regions and income groups, raising the need for data-driven insights into the factors influencing maternal health.


## Key Features

* **Single-Model MMR Prediction Engine:** Sends structured state, demographic, care-continuum, and facility-readiness features through a FastAPI proxy to the deployed WML `v4` MMR prediction endpoint (`01a25655-856b-777b-b945-31f548eab4f5`).
* **Derived Risk & SDG 3.1 Intelligence:** Computes the gap to the `< 70` SDG 3.1 target, maps predicted MMR into urgency tiers (`Low`, `Moderate`, `High`, `Critical`) and a `0–100` vulnerability score, and estimates 2030 trajectory status.
* **Interactive What-If Policy Simulator:** Allows health planners and reviewers to adjust key levers—such as **4+ Antenatal Care (ANC 4+) visits**, **Institutional Deliveries**, **48-hour Postnatal Care**, and **Adolescent Birth Rate**—and immediately compare baseline vs. simulated MMR and improvement gains.
* **Bottleneck Diagnostics & Policy Briefs:** Highlights the top priority intervention lever and generates structured action briefs aligned with **WHO**, **UNICEF**, and **MoHFW SUMAN** maternal health frameworks.
* **Resilient Fallback Mode:** Automatically falls back to calibrated local sensitivity scoring if the backend proxy or WML endpoint is unreachable during demos or offline testing.

---

## Project Structure

```text
MaatriSight/
├── backend.py                  # FastAPI backend, IBM IAM token manager & WML scoring proxy
├── index.html                  # Interactive frontend dashboard & What-If simulator
├── maatrisight_ready_to_use.csv # Dataset (1,200 rows, 38 clinical, infrastructure & SRS features)
└── README.md                   # Project documentation

## Architecture

[ Browser UI (index.html) ]
        │
        ▼  POST /api/predict-mmr
[ FastAPI Backend Proxy (backend.py) ]
        │  Exchange API Key -> Cached IAM Bearer Token
        ▼  POST /ml/v4/deployments/{deployment_id}/predictions
[ IBM Watson Machine Learning (MMR Regressor) ]
        │  Returns predicted_mmr
        ▼
[ Derived Risk Tier, SDG 3.1 Gap, 2030 Trajectory & Policy Brief ]

## Technologies Used

* **IBM Watson & Cloud:** IBM Watson Studio (`watsonx.ai`), IBM Watson Machine Learning (`v4` MMR endpoint `01a25655-856b-777b-b945-31f548eab4f5`), IBM Granite (policy brief generation), IBM Cloud IAM, and Cloud Object Storage.
* **Data & ML:** Python, `pandas`, `NumPy`, `scikit-learn`, `joblib`, and `ibm-watson-studio-lib` on `maatrisight_ready_to_use.csv` (1,200 rows, 38 features).
* **Backend:** FastAPI, Uvicorn, Requests, and Pydantic (`/api/predict-mmr` proxy + IAM token caching).
* **Frontend:** HTML5, CSS3, and Vanilla JavaScript (What-If simulator, derived SDG 3.1 / Risk Tier metrics, and fallback scoring).

## Environment Variables

Create a .env file:

IBM_CLOUD_API_KEY=your_api_key
DEPLOYMENT_URL=your_deployment_url

Built by: Shine
