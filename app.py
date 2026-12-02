"""ClassLens: single-file Streamlit app for evidence-first online class quality review."""
import re
import tempfile
from collections import Counter
from pathlib import Path

import cv2
import streamlit as st

# Professional colour palette & typography constants
COLOR_BG = "#F8FAFC"
COLOR_SIDEBAR = "#2A4363"
COLOR_ACCENT = "#1E88E5"
COLOR_SUCCESS = "#4CAF50"
COLOR_WARNING = "#FF9800"
COLOR_ERROR = "#F44336"
COLOR_CARD = "#FFFFFF"
COLOR_TEXT = "#212121"
COLOR_TEXT_SECONDARY = "#666666"
FONT_HEADER = "Helvetica, sans-serif"
FONT_BODY = "Georgia, serif"
PRIMARY_COLOR = "#1E88E5"
SECONDARY_COLOR = "#6C757D"


def badge_colour(impact: str) -> str:
    """Return a CSS class name based on the evidence impact string."""
    mapping = {"positive": "badge-positive", "needs improvement": "badge-negative", "neutral": "badge-neutral"}
    return mapping.get(impact, "badge-neutral")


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
    return {
        "duration": frames / fps,
        "fps": fps,
        "frames": int(frames),
        "brightness": sum(brightness) / len(brightness) if brightness else 0,
    }


def transcript_signals(text: str) -> dict:
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    turns = [tuple(x.strip() for x in line.split(":", 1)) for line in lines if ":" in line and "-->" not in line]
    speakers = Counter(name for name, _ in turns)
    teacher = speakers.most_common(1)[0][0] if speakers else "Teacher"
    speech = " ".join(words for name, words in turns if name == teacher)
    lower = speech.lower()
    return {
        "questions": speech.count("?"),
        "students": max(0, len(speakers) - 1),
        "named_students": len(set(re.findall(r"\b[A-Z][a-z]{2,}\b", speech))),
        "welcome": bool(re.search(r"\b(welcome|good (morning|evening)|introduc)", lower)),
        "closure": bool(re.search(r"\b(bye|see you|homework|next class)", lower)),
        "homework": bool(re.search(r"\b(homework|assignment|practice)", lower)),
    }


def render_result_card(result: dict) -> None:
    """Render a polished result card with score, label, and dimensions chart."""
    label = result["label"]
    score = result["score"]
    if label == "Excellent":
        card_class = "card success"
        badge = "badge-positive"
    elif label == "Good":
        card_class = "card success"
        badge = "badge-positive"
    elif label == "Average":
        card_class = "card warning"
        badge = "badge-neutral"
    else:
        card_class = "card error"
        badge = "badge-negative"

    st.markdown(
        f"""
        <div class="{card_class}">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <span>Assessment Result</span>
                <span class="metric-badge {badge}">{label}</span>
            </div>
            <h2 style="font-size: 2.5rem; margin: 0.5rem 0 0.3rem 0; color: {COLOR_SIDEBAR};">{score}/100</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    import json

    k1, k2, k3 = st.columns(3)
    k1.metric("Overall Score", f"{score}/100")
    k2.metric("Rating", label)
    k3.metric("Class Duration", f"{result['duration_seconds'] / 60:.1f} min")

    st.subheader("Dimension Scores")
    dimensions = result["dimensions"]
    for dim, val in dimensions.items():
        max_val = 30 if dim in ("teaching", "structure") else 20
        st.progress(min(1.0, val / max_val), text=f"{dim.title()}: {val}/{max_val}")

    positives = [x["metric"] for x in result["evidence"] if x["impact"] == "positive"]
    gaps = [x["metric"] for x in result["evidence"] if x["impact"] == "needs improvement"]

    col1, col2 = st.columns(2)
    with col1:
        st.success(f"**Strengths:** {', '.join(positives) or 'insufficient transcript evidence'}")
    with col2:
        st.warning(f"**Improve:** {', '.join(gaps) or 'no material gaps detected'}")

    with st.expander("View Detailed Evidence", expanded=True):
        st.dataframe(result["evidence"], hide_index=True, use_container_width=True)

    st.download_button(
        "Download Evidence Report (JSON)",
        data=json.dumps(result, indent=2),
        file_name="classlens_report.json",
        mime="application/json",
    )


def analyze(video: Path, transcript: str = "", technical: list | None = None) -> dict:
    inspection, technical = inspect_video(video), list(technical or [])
    if inspection["brightness"] and inspection["brightness"] < 35:
        technical.append("Very dark sampled frames")
    s = (
        transcript_signals(transcript)
        if transcript
        else {"questions": 0, "students": 0, "named_students": 0, "welcome": False, "closure": False, "homework": False}
    )
    teaching = min(30, s["questions"] * 2 + min(10, s["named_students"]))
    structure = 10 * s["welcome"] + 10 * s["closure"] + 10 * s["homework"]
    participation, reliability = min(20, s["students"] * 3 + s["named_students"]), max(0, 20 - 7 * len(technical))
    total = min(100, teaching + structure + participation + reliability)
    label = "Excellent" if total >= 75 else "Good" if total >= 55 else "Average" if total >= 35 else "Poor"
    evidence = [
        {"metric": "Class duration", "value": f"{inspection['duration'] / 60:.1f} minutes", "impact": "neutral"},
        {"metric": "Teacher questions", "value": str(s["questions"]), "impact": "positive" if s["questions"] >= 5 else "needs improvement"},
        {"metric": "Students addressed", "value": str(s["named_students"]), "impact": "positive" if s["named_students"] >= 3 else "needs improvement"},
        {
            "metric": "Lesson structure",
            "value": ", ".join(
                x for x in ("welcome" if s["welcome"] else "", "closure" if s["closure"] else "", "homework" if s["homework"] else "") if x
            ) or "not detected",
            "impact": "positive" if structure >= 20 else "needs improvement",
        },
    ]
    evidence += [{"metric": "Technical issue", "value": issue, "impact": "needs improvement"} for issue in technical]
    return {
        "label": label,
        "score": total,
        "dimensions": {"teaching": teaching, "structure": structure, "participation": participation, "technical": reliability},
        "evidence": evidence,
        "duration_seconds": inspection["duration"],
        "video_inspection": inspection,
    }


def page_styles() -> None:
    st.markdown(
        """
        <style>
        .main-header {
            font-size: 2.5rem;
            font-weight: 700;
            margin-bottom: 0.25rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(page_title="Class Lens", page_icon="🎓", layout="wide")
    page_styles()
    st.markdown('<p class="main-header" style="font-size:4.5rem; font-weight:800; line-height:1.1;">ClassLens</p>', unsafe_allow_html=True)
    st.caption("Evidence-first quality review for online classes")
    st.markdown(
        "**Class Lens** helps educators and institutions review online class quality using evidence-first analysis."
    )

    st.markdown('<div class="card"><h3 style="margin-top:0;">Upload Materials</h3>', unsafe_allow_html=True)
    video = st.file_uploader("Upload a class recording", type=["mp4", "mov", "mkv", "webm"])
    vtt = st.file_uploader("Optional transcript (.vtt or .txt)", type=["vtt", "txt"])
    st.markdown("</div>", unsafe_allow_html=True)

    st.subheader("Known Technical Issues")
    col1, col2, col3 = st.columns(3)
    with col1:
        camera = st.checkbox("Camera or teacher not visible")
    with col2:
        audio = st.checkbox("Audio or clarity issue")
    with col3:
        lighting = st.checkbox("Poor lighting/background")

    if st.button("Assess Class", type="primary"):
        if not video:
            st.error("Please upload a class recording first.")
            return

        issues = [
            "Camera or teacher not visible" if camera else None,
            "Audio/transcription clarity issue" if audio else None,
            "Lighting/background issue" if lighting else None,
        ]
        issues = [i for i in issues if i]  # filter out None

        with st.spinner("Analyzing recording..."):
            with tempfile.TemporaryDirectory() as directory:
                video_path = Path(directory) / "recording"
                video_path.write_bytes(video.getvalue())
                text = vtt.getvalue().decode("utf-8", errors="replace") if vtt else ""

                try:
                    result = analyze(video_path, text, issues)
                    st.session_state.result = result
                except Exception as err:
                    st.error(f"Could not analyse recording: {err}")
                    return

    if result := st.session_state.get("result"):
        render_result_card(result)

    st.divider()
    st.markdown(
        """
        **Features:**
        - Video technical analysis (brightness, lighting)
        - Transcript speech analysis (speaker detection, question count)
        - Holistic scoring (teaching, structure, participation, reliability)
        - Downloadable evidence report
        """
    )
    st.caption("Privacy: Files are processed locally and deleted after analysis.")


if __name__ == "__main__":
    main()