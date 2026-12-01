"""Transparent local signals for a classroom-quality assessment."""
import re
from collections import Counter
from pathlib import Path

import cv2


def inspect_video(video: Path) -> dict:
    cap = cv2.VideoCapture(str(video))
    fps, frames = cap.get(cv2.CAP_PROP_FPS), cap.get(cv2.CAP_PROP_FRAME_COUNT)
    if not cap.isOpened() or fps <= 0 or frames <= 0:
        raise RuntimeError("The uploaded file could not be opened as a video.")
    brightness = []
    for at in (0.1, 0.5, 0.9):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(frames * at))
        ok, frame = cap.read()
        if ok:
            brightness.append(float(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).mean()))
    cap.release()
    return {"duration": frames / fps, "fps": fps, "frames": int(frames), "brightness": sum(brightness) / len(brightness) if brightness else 0}


def transcript_signals(text: str) -> dict:
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    turns = [tuple(x.strip() for x in line.split(":", 1)) for line in lines if ":" in line and "-->" not in line]
    speakers = Counter(name for name, _ in turns)
    teacher = speakers.most_common(1)[0][0] if speakers else "Teacher"
    speech = " ".join(words for name, words in turns if name == teacher)
    lower = speech.lower()
    return {"questions": speech.count("?"), "students": max(0, len(speakers) - 1),
            "named_students": len(set(re.findall(r"\b[A-Z][a-z]{2,}\b", speech))),
            "welcome": bool(re.search(r"\b(welcome|good (morning|evening)|introduc)", lower)),
            "closure": bool(re.search(r"\b(bye|see you|homework|next class)", lower)),
            "homework": bool(re.search(r"\b(homework|assignment|practice)", lower))}


def analyze(video: Path, transcript: str = "", technical: list[str] | None = None) -> dict:
    inspection, technical = inspect_video(video), list(technical or [])
    if inspection["brightness"] and inspection["brightness"] < 35:
        technical.append("Very dark sampled frames")
    s = transcript_signals(transcript) if transcript else {"questions": 0, "students": 0, "named_students": 0, "welcome": False, "closure": False, "homework": False}
    teaching = min(30, s["questions"] * 2 + min(10, s["named_students"]))
    structure = 10 * s["welcome"] + 10 * s["closure"] + 10 * s["homework"]
    participation, reliability = min(20, s["students"] * 3 + s["named_students"]), max(0, 20 - 7 * len(technical))
    total = min(100, teaching + structure + participation + reliability)
    label = "Excellent" if total >= 75 else "Good" if total >= 55 else "Average" if total >= 35 else "Poor"
    evidence = [{"metric": "Class duration", "value": f"{inspection['duration'] / 60:.1f} minutes", "impact": "neutral"},
                {"metric": "Teacher questions", "value": str(s["questions"]), "impact": "positive" if s["questions"] >= 5 else "needs improvement"},
                {"metric": "Students addressed", "value": str(s["named_students"]), "impact": "positive" if s["named_students"] >= 3 else "needs improvement"},
                {"metric": "Lesson structure", "value": ", ".join(x for x in ("welcome" if s["welcome"] else "", "closure" if s["closure"] else "", "homework" if s["homework"] else "") if x) or "not detected", "impact": "positive" if structure >= 20 else "needs improvement"}]
    evidence += [{"metric": "Technical issue", "value": issue, "impact": "needs improvement"} for issue in technical]
    return {"label": label, "score": total, "dimensions": {"teaching": teaching, "structure": structure, "participation": participation, "technical": reliability}, "evidence": evidence, "duration_seconds": inspection["duration"], "video_inspection": inspection}
