# 🎓 ClassLens

**Evidence-first quality review for online classes — in seconds.**

Upload a class recording (and optional `.vtt`/`.txt` transcript) to get an instant, transparent breakdown across **Teaching**, **Structure**, **Participation**, and **Technical Reliability** — with zero black-box scoring.

---

## ✨ Why ClassLens?

- **Evidence-First Scoring (0–100):** Every point is backed by observable signals (teacher questions, named students, lesson structure, frame brightness, and duration).
- **Zero Setup Backend:** Runs as a single, self-contained Streamlit app.
- **Privacy-First:** Recordings are processed locally in a temporary directory and deleted immediately after analysis.
- **Exportable Reports:** Download full assessment results as JSON in one click.

---

## 🚀 Quick Start

```bash
git clone https://github.com/mselvavijay/ClassLens-Humanity.git
cd ClassLens-Humanity
python -m venv venv
.\venv\Scripts\activate      # Windows
pip install -r requirements.txt
streamlit run app.py
```

Open **http://localhost:8501**, upload a video, and click **Assess Class**.

---

## 📊 Scoring Breakdown

| Dimension | Max | Signals |
| :--- | :---: | :--- |
| **Teaching** | 30 | Questions asked, students addressed by name |
| **Structure** | 30 | Welcome, closure, and homework/practice cues |
| **Participation** | 20 | Distinct speakers & student engagement |
| **Technical** | 20 | Video brightness & reported audio/camera issues |

---

## 🛠️ Tech Stack

`Python` · `Streamlit` · `OpenCV`
