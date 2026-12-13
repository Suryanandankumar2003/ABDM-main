# Streamlit frontend

The web app people use in the browser. It talks to the FastAPI backend in `../backend` and holds no data of its own.
Installation, accounts and how to use each page are in the main [README](../README.md).

## Run

Start the backend first, then:

```powershell
cd F:\projects\aayushman-bharat\ABDM-main\frontend
.\.venv\Scripts\streamlit.exe run streamlit_app.py      # http://localhost:8501
```

First time on a new computer: `python -m venv .venv` and `.\.venv\Scripts\pip install -r requirements.txt`.
Backend on another address or port: `$env:ABDM_API_URL = "http://127.0.0.1:8001/api"` before `streamlit run`.

## Files

| Path | What |
|---|---|
| `streamlit_app.py` | Sign-in gate, the left menu (filtered by the user's permissions; doctors get *My profile* instead of *Doctors* and *Hospital profile*), hidden detail pages |
| `api.py` | Backend client: sends the sign-in token, goes back to sign-in when the session ends |
| `ui.py` | Shared helpers: formatting, status badges, patient search, tables, messages |
| `patient_form.py` | Patient form used by *Register patient* and the patient page |
| `abha_fetch.py` | *Get details from ABHA* box on *Register patient* |
| `app_pages/` | One file per page. Detail pages open with `?id=`: `patient`, `patient_history`, `consultation`, `prescription`, `document`, `fhir_record` |
| `static/` | Logo and icon |

## Notes

- A row is opened with an **Open …** selector under each table.
- Diagnoses, medicines, lab results and OCR-read fields are edited in editable tables.
- *HIU requests* has a **New request** button that opens the request form in a pop-up window.
- PDF documents are shown with `st.pdf` when the optional `streamlit[pdf]` extra is installed; otherwise they can be
  downloaded and their text is shown.
