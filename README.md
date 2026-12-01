# ClassLens — Humaniti AI Build Challenge

ClassLens is a FastAPI assessment service with a Streamlit dashboard. It scores an online class as **Poor, Average, Good, or Excellent** from local video inspection, an optional VTT transcript, and reviewer-confirmed technical issues.

## Run locally

Open two PowerShell terminals in this folder.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn api:app --port 8000
```

In the second terminal:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

Open the Streamlit URL printed in the terminal, usually `http://localhost:8501`.

## Privacy

Uploads exist only in a temporary API directory during analysis. Do not commit or expose the supplied recordings or transcripts. Use an external AI service only with organiser permission.
