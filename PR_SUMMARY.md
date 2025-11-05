Title: ECRI Streamlit MVP (demo)

Summary:

- Adds a minimal Streamlit MVP that calculates an Environmental–Clinical Risk Index (ECRI)
  using reproducible synthetic environmental data seeded by ZIP code.
- Files added: `app.py`, `requirements.txt`, `README.md`, `.gitignore`, `.streamlit/config.toml`.

Notes for reviewers:

- This change was committed to `main` for expediency; this branch contains only this small
  PR metadata file so reviewers can open a PR for discussion without touching the main code.
- The synthetic generator (`generate_env`) is intentionally simple and should be replaced
  with Tempra Labs or other data sources in a follow-up.

Checklist:

- [ ] Review `app.py` for domain/UX suggestions.
- [ ] Discuss weights/thresholds with domain experts before production use.
