# ECRI Streamlit MVP (demo)

This repository contains a minimal Streamlit MVP that computes an Environmental–Clinical Risk Index (ECRI) using synthetic data. It's intended as a transparent demo for clinicians and data teams; the synthetic generator can later be replaced with Tempra Labs or other real-time APIs.

Quickstart
1. Create a Python 3.10+ virtual environment and activate it.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
streamlit run app.py
```

Codespaces
- In a GitHub Codespace run the same commands. Then open the forwarded port (usually 8501) using the Codespaces "Ports" view or the browser preview.

Notes for developers
- Replace `generate_env()` in `app.py` with Tempra Labs data access when ready; keep the function signature (zip_code, n).
- Weights and thresholds in `app.py` are placeholders for demonstration and should be validated before clinical use.

License / disclaimer
- Demo code only. Not for clinical decision-making.
