import tempfile
from pathlib import Path
import streamlit as st
from analyzer import analyze

st.set_page_config(page_title="ClassLens", page_icon="🎓", layout="wide")
st.title("ClassLens")
st.caption("Evidence-first quality review for online classes")
with st.sidebar:
    st.header("Privacy")
    st.info("Files are temporarily processed locally by the API and deleted after analysis.")
    st.header("Known technical issues")
    camera = st.checkbox("Teacher/camera not visible")
    audio = st.checkbox("Audio or clarity issue")
    lighting = st.checkbox("Poor lighting/background")
video = st.file_uploader("Upload a class recording", type=["mp4", "mov", "mkv", "webm"])
vtt = st.file_uploader("Optional transcript (.vtt)", type=["vtt", "txt"])
if video and st.button("Assess class", type="primary"):
    issues = [label for label, checked in [("Camera or teacher not visible", camera), ("Audio/transcription clarity issue", audio), ("Lighting/background issue", lighting)] if checked]
    with tempfile.TemporaryDirectory() as directory:
        video_path = Path(directory) / "recording"
        video_path.write_bytes(video.getvalue())
        text = vtt.getvalue().decode("utf-8", errors="replace") if vtt else ""
        try:
            st.session_state.result = analyze(video_path, text, issues)
        except Exception as error:
            st.error(f"Could not analyse recording: {error}")
if result := st.session_state.get("result"):
    st.metric("Assessment", result["label"], f"{result['score']}/100")
    st.bar_chart(result["dimensions"])
    st.subheader("Observed evidence"); st.dataframe(result["evidence"], hide_index=True, use_container_width=True)
    positives = [x["metric"] for x in result["evidence"] if x["impact"] == "positive"]
    gaps = [x["metric"] for x in result["evidence"] if x["impact"] == "needs improvement"]
    st.write(f"Strengths: {', '.join(positives) or 'insufficient transcript evidence'}. Improve: {', '.join(gaps) or 'no material gaps detected'}.")
