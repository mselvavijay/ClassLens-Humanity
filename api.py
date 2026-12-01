import json
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from analyzer import analyze

app = FastAPI(title="ClassLens API", version="1.0.0")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/assess")
async def assess(recording: UploadFile = File(...), transcript: UploadFile | None = File(None), technical_issues: str = Form("[]")):
    if not (recording.content_type or "").startswith("video/"):
        raise HTTPException(415, "recording must be a video file")
    try:
        issues = json.loads(technical_issues)
        assert isinstance(issues, list) and all(isinstance(x, str) for x in issues)
    except (ValueError, AssertionError):
        raise HTTPException(422, "technical_issues must be a JSON string array")
    with tempfile.TemporaryDirectory() as directory:
        video = Path(directory) / "recording"
        video.write_bytes(await recording.read())
        text = (await transcript.read()).decode("utf-8", errors="replace") if transcript else ""
        try:
            return analyze(video, text, issues)
        except RuntimeError as error:
            raise HTTPException(503, str(error))
        except Exception as error:
            raise HTTPException(422, f"Could not analyse recording: {error}")
