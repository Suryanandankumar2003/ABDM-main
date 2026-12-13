# ABDM Hospital Platform

A hospital record system for India's **Ayushman Bharat Digital Mission (ABDM)**. Each hospital keeps its own
patients, consultations and prescriptions, turns approved records into **FHIR** documents, and shares them with other
hospitals **only when the patient gives consent**, using their **ABHA address**. Paper documents can be uploaded and
read with **OCR**, and a doctor always checks them before they count.

The project has two parts that run side by side:

- **Backend**: FastAPI (Python), in `backend/`. It holds all the rules and talks to the database.
- **Frontend**: a Streamlit web app (Python), in `frontend/`. This is what people use in the browser.

> **ABDM is simulated.** The ABDM gateway, the consent manager and the patient's ABHA app are simulated inside this
> project. The hospitals in the database exchange records with each other the way ABDM does, including encryption, but
> nothing is sent to the real ABDM servers. See [Simulation and limitations](#simulation-and-limitations).

## Contents

1. [What it does](#what-it-does)
2. [Project folders](#project-folders)
3. [Installation (Windows)](#installation-windows)
4. [Running the app](#running-the-app)
5. [Configuration: backend\.env](#configuration-backendenv)
6. [Accounts and sign-in](#accounts-and-sign-in)
7. [Menu: who sees what](#menu-who-sees-what)
8. [How to use it](#how-to-use-it)
9. [Several hospitals](#several-hospitals)
10. [Helper scripts](#helper-scripts)
11. [Database, migrations and backups](#database-migrations-and-backups)
12. [Troubleshooting](#troubleshooting)
13. [Security](#security)
14. [Flow diagrams](#flow-diagrams)
15. [Simulation and limitations](#simulation-and-limitations)

## What it does

| Area | What it does |
|---|---|
| **Hospital** | Hospital profile, staff accounts, doctors, roles and permissions, audit log. Each hospital sees only its own data |
| **Patients** | Register patients with a duplicate check. Optional ABHA number and ABHA address, which are not trusted until verified. *Get details from ABHA* fills the form after the patient approves |
| **Clinical** | Consultations (vitals, complaint, findings, diagnoses with ICD-10, plan), prescriptions approved by the doctor, medical history |
| **Document OCR** | Upload a PDF, scan, phone photo, DOCX or TXT. OCR.space reads it, rules split the text into fields (patient, doctor, medicines, diagnoses, vitals, lab results), staff check the fields and a doctor approves |
| **FHIR** | Approved records become FHIR R4 documents for the 7 ABDM record types, checked with the official HL7 validator |
| **ABDM HIP** (share) | Verify a patient's ABHA address, link their validated records to it, and send those records when the patient consents |
| **ABDM HIU** (receive) | Ask a patient's consent to get their records from other hospitals, receive them encrypted, store them sealed, and show a timeline and lab trends |
| **Patient portal** | A patient signs in with their ABHA address to see their records from every hospital, and approves or denies requests |

## Project folders

```
ABDM-main/
├─ backend/                  FastAPI backend
│  ├─ app/
│  │  ├─ main.py             starts the API, adds the routers
│  │  ├─ config.py           reads settings from backend\.env
│  │  ├─ database.py         database connection
│  │  ├─ models.py           database tables (SQLAlchemy)
│  │  ├─ schemas.py          shapes of API requests and answers (Pydantic)
│  │  ├─ security.py         passwords, sessions, roles and permissions
│  │  ├─ services.py         shared helpers: audit log, paging
│  │  ├─ demo.py             the 3 demo hospitals, their staff and patients
│  │  ├─ abha_profile.py     "Get details from ABHA"
│  │  ├─ fhir.py             records → FHIR documents
│  │  ├─ hip.py              sharing records (HIP), encryption, simulated ABDM
│  │  ├─ hiu.py              receiving records (HIU), sealed storage
│  │  ├─ ocr/                OCR: engine.py (OCR.space), parser.py (rules), extraction.py
│  │  └─ routers/            the API: one file per area (auth, patients, consultations, hip, hiu, …)
│  ├─ migrations/            database structure changes, step by step (Alembic)
│  ├─ scripts/               helper scripts (add a hospital, reset a password, demo data, …)
│  ├─ init_db.py             creates or upgrades the database
│  ├─ requirements.txt       Python packages for the backend
│  ├─ .env.example           example settings; copy it to .env
│  └─ .env                   your settings and secrets (never share or upload this file)
├─ frontend/                 Streamlit app
│  ├─ streamlit_app.py       sign-in, left menu, page list
│  ├─ api.py                 talks to the backend
│  ├─ ui.py                  shared helpers (formatting, patient search, tables)
│  ├─ abha_fetch.py          "Get details from ABHA" box on Register patient
│  ├─ patient_form.py        patient form used by several pages
│  ├─ app_pages/             one file per page
│  └─ requirements.txt       Python packages for the frontend
├─ database/                 hospital.db (SQLite) and backup copies
└─ prescription/             sample documents to try OCR with (fictional data)
```

## Installation (Windows)

You need **Python 3.11 or newer**. Internet is needed the first time, for the packages, the HL7 validator and OCR.

### 1. Backend

```powershell
cd F:\projects\aayushman-bharat\ABDM-main\backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `backend\.env` and fill in:

- `JWT_SECRET`: a long random secret. Make one with the command below and paste it after `JWT_SECRET=`:
  ```powershell
  .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
  ```
- `ADMIN_PASSWORD`: the password for the first administrator, `admin`. Use letters and digits, at least 8 characters.
- `OCR_SPACE_API_KEY`: your OCR.space key (see [OCR key](#ocr-key)). You can leave it empty and add it later.

### 2. Database

```powershell
.\.venv\Scripts\python.exe init_db.py --demo
```

This creates `database\hospital.db` with 3 demo hospitals, their staff, doctors and patients. Leave out `--demo` to
get only one hospital and its `admin`.

### 3. HL7 validator (optional, for FHIR validation)

```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_validator.ps1
```

This downloads Java 21 and the HL7 FHIR validator into `backend\tools`. Without it the app still works, but FHIR
records cannot be validated, so they cannot be shared with other hospitals.

### 4. Frontend

```powershell
cd ..\frontend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
```

### OCR key

Get a free key at https://ocr.space/ocrapi ("Register for free API key"). It arrives by email. Put it in
`backend\.env`:

```
OCR_SPACE_API_KEY=K81234567888957
```

No spaces or quotes. Then **restart the backend**, because `.env` is only read when the backend starts. The free plan
reads files up to 1 MB and PDFs up to 3 pages; bigger photos are made smaller automatically. Without a key, DOCX and
TXT files still work, but scans, photos and PDFs cannot be read.

## Running the app

Open **two** PowerShell windows.

**Window 1: backend** (http://localhost:8000)

```powershell
cd F:\projects\aayushman-bharat\ABDM-main\backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

**Window 2: frontend** (http://localhost:8501)

```powershell
cd F:\projects\aayushman-bharat\ABDM-main\frontend
.\.venv\Scripts\streamlit.exe run streamlit_app.py
```

The browser opens the sign-in page. Stop either one with **Ctrl+C**.

- `--reload` restarts the backend by itself when you change a `.py` file. It does **not** notice changes to `.env`:
  restart it yourself after editing `.env`.
- Use the project's `.venv` as shown. A global Streamlit older than 1.57 does not work, and the app says so.
- If the backend runs on another address or port, tell the frontend before starting it:
  `$env:ABDM_API_URL = "http://127.0.0.1:8001/api"`.
- API documentation, with *Try it out*: http://localhost:8000/docs (85 operations). Click *Authorize* and paste the
  `access_token` that `POST /api/auth/login` returns.

## Configuration: backend\.env

Only these settings exist. Anything else in `.env` is ignored.

| Setting | Default | What it does |
|---|---|---|
| `JWT_SECRET` | *(required)* | Secret that signs sign-in sessions. At least 32 characters; the example value is refused |
| `ADMIN_USERNAME`, `ADMIN_PASSWORD` | `admin`, *(required by init_db.py)* | First administrator, created by `init_db.py`. The example password is refused |
| `HOSPITAL_NAME`, `HOSPITAL_CODE` | `City General Hospital`, `CGH` | The first hospital that `init_db.py` creates. The code is the patient ID prefix (`CGH-000001`) |
| `DATABASE_URL` | `database\hospital.db` (SQLite) | Where the database is. Any SQLAlchemy address works, e.g. PostgreSQL |
| `JWT_EXPIRE_MINUTES` | `480` | Longest time a sign-in lasts (8 hours) |
| `SESSION_IDLE_MINUTES` | `30` | Sign out after this many minutes without use |
| `COOKIE_SECURE` | `true` | Session cookie only over https. Browsers accept it on `localhost` too |
| `PASSWORD_SCRYPT_N` | `32768` | Strength of password hashing. Older hashes are upgraded at the next sign-in |
| `CORS_ORIGINS` | `http://localhost:5173,…` | Browser addresses allowed to call the API directly |
| `OCR_SPACE_API_KEY` | *(empty)* | OCR.space key. Needed for scans, photos and PDFs |
| `OCR_SPACE_ENGINE` | `3` | OCR engine 1, 2 or 3. 3 reads handwriting best; if it fails, 2 is tried |
| `OCR_SPACE_URL` | `https://api.ocr.space/parse/image` | Change only if you have a PRO key with its own address |
| `OCR_SPACE_MAX_KB` | `1000` | Bigger images are made smaller to fit the free plan |
| `UPLOAD_DIR`, `MAX_UPLOAD_MB` | `backend\uploads`, `20` | Where uploaded documents are kept, and the largest file allowed |
| `FHIR_VALIDATOR_JAR`, `JAVA_PATH` | `backend\tools\…` | HL7 validator and Java, installed by `setup_validator.ps1` |
| `FHIR_TX_SERVER` | `https://tx.fhir.org` | Code server for validation and ICD-10 checks. `n/a` = offline, no code checks |
| `ABDM_HIP_ID`, `ABDM_HIU_ID` | *(empty)* | ABDM IDs for a hospital that has none on its *Hospital profile* |
| `RECORD_SEALING_KEY` | *(empty)* | Key that seals records received from other hospitals. Empty = a key made from `JWT_SECRET`. After setting or changing it, run `scripts\reseal_records.py` |
| `RECORD_SEALING_OLD_KEYS` | *(empty)* | Earlier sealing keys, comma-separated, so old records stay readable after a change |
| `ALLOW_STAFF_CONSENT_SIMULATION` | `false` | Testing only. Lets staff answer consent requests for the patient. Keep it `false` |

**Never share `.env`** or upload it to GitHub: it holds your secrets and keys. `.gitignore` already leaves it out.
`backend\.env.example` has the same setting names with **no values**, so it is safe to upload as an example.

## Accounts and sign-in

Staff sign in with their **username**, patients with their **ABHA address**. Each user sees only their own
hospital's data. The app signs out after 30 minutes without activity.

### Demo accounts (new database from `init_db.py --demo`)

All demo staff use the password **`Demo@1234`**. `admin` uses the `ADMIN_PASSWORD` from `.env`.

| Hospital | Administrator | Doctors | Reception | Health information staff |
|---|---|---|---|---|
| City General Hospital (CGH, Mumbai) | `admin` | `dr.mehta`, `dr.rao` | `reception` | `hims` |
| Green Valley Multispeciality Hospital (GVH, Bengaluru) | `gvh.admin` | `gvh.shetty`, `gvh.kulkarni` | `gvh.reception` | `gvh.hims` |
| Riverside Medical Centre (RMC, New Delhi) | `rmc.admin` | `rmc.malhotra`, `rmc.sheikh` | `rmc.reception` | `rmc.hims` |

**Patient sign-ins** (ABHA address, like `surya@abdm`) are not made by `init_db.py`. Run
`scripts\seed_more_patients.py` to give every patient a sign-in (see [Helper scripts](#helper-scripts)).

**If you restored an older database** from `database\`, its accounts keep the passwords they had then, not
`Demo@1234`.

### Passwords

- **Change your own password**: *My account* → *Change password*. This signs out your other devices.
- **Forgotten password**: an administrator resets it on *Staff*, or from the backend folder:
  ```powershell
  .\.venv\Scripts\python.exe scripts\reset_password.py dr.mehta
  ```
- **Sign out everywhere**: *My account* → *Sign out everywhere*.
- **5 wrong passwords** in 15 minutes from one computer block that username there for 15 minutes. Wait, then try
  again.

## Menu: who sees what

The left menu shows only the pages a role may use. Permissions are set in `backend\app\security.py` (`ROLES`).

| Page | Admin | Doctor | Reception | Health info staff | Patient |
|---|:-:|:-:|:-:|:-:|:-:|
| Dashboard | ✓ | ✓ | ✓ | ✓ | |
| Register patient | ✓ | ✓ | ✓ | | |
| Consultations, Prescriptions | ✓ | ✓ | | ✓ | |
| Documents (OCR), FHIR records | ✓ | ✓ | | ✓ | |
| ABDM HIP | ✓ | | | ✓ | |
| HIU requests | ✓ | ✓ | | ✓ | |
| Retrieved records | ✓ | ✓ | | | |
| Doctors, Hospital profile | ✓ | | ✓ | ✓ | |
| Staff | ✓ | | | | |
| Audit logs | ✓ | | | ✓ | |
| My profile (own details + linked hospital) | | ✓ | | | |
| My account (password, sign out everywhere) | ✓ | ✓ | ✓ | ✓ | ✓ |
| My health record, Consent requests | | | | | ✓ |

- **Doctors** do not see the doctor list or the hospital profile. *My profile* shows their own details and the
  hospital they are linked to.
- **There is no patients list page.** Open a patient from:
  - *Dashboard* → *Recent patients* (the last 5 registered)
  - a consultation or prescription (click the patient's name)
  - *Register patient*, when the duplicate check finds them (*Open*)
  - the patient search inside *New consultation*, *HIU requests* → *New request*, *ABDM HIP*, *Retrieved records*

## How to use it

### Register a patient

*Register patient* → fill in name, gender, date of birth, mobile and address (ABHA number and ABHA address are
optional) → *Save*. If a similar patient already exists, you see them with an *Open* link and must confirm that this
is a different person. Patient IDs look like `CGH-000004`.

**Get details from ABHA** (top of *Register patient*): enter the patient's ABHA address or 14-digit ABHA number →
*Ask patient to share*. The patient approves in their ABHA app; in this project, that means signing in with their ABHA
address → *Consent requests* → *Share your basic details?* → *Approve*. The form then fills itself and the ABHA is
marked verified. Only the patient can approve. The request expires after 10 minutes.

### Consultation and prescription (doctor)

1. *Consultations* → *New consultation* → find the patient → *Start consultation*. You can also click *Start
   consultation* on the patient's page.
2. Enter vitals, chief complaint, findings, diagnoses (ICD-10 optional) and plan. It stays a **draft** until you
   *Finalize*; after that it is locked.
3. Prescription: add medicines (dose, route, frequency, duration) → *Submit* → the prescribing doctor *Approves*.
4. Finalized consultations and approved prescriptions appear in the patient's *Medical history*.

### Documents (OCR)

1. *Documents (OCR)* → upload a file and choose the patient. Sample files are in `prescription\`.
2. OCR reads it and the rules fill separate fields. The review screen shows the original, the full text OCR read, and
   each field with its confidence. Fields below 80 % are marked to check.
3. Accept, edit or reject the marked fields; choose the responsible doctor → *Submit for approval*.
4. A **doctor** *Approves* it, or *Returns it for correction* with a reason.
5. You get a warning if the name, mobile or gender on the paper differ from the registered patient.

OCR only suggests values. People check them, a doctor approves, and only then is a FHIR record made.

### FHIR records

Every approved consultation, prescription or document gets a FHIR record. *FHIR records* → open one → *Validate*
(HL7 validator, about a minute). Only a record that validates with **0 errors** can be shared with other hospitals.

### Share this hospital's records (ABDM HIP)

*ABDM HIP* (administrator, health information staff):

1. *Patient linking* → find the patient → **Verify ABHA and get link token**. The patient needs an ABHA address on
   their record. In simulation, if the ABHA account does not exist yet, create it under *Simulator: ABHA account*.
2. **Link records to the ABHA address**: choose the validated records → *Link selected records*.
3. When another hospital asks and the patient approves, the linked records are encrypted and sent automatically.
   *Consents* lists every consent received, *Linked records* every linked record, and *Network* the hospitals.

### Get records from another hospital (ABDM HIU)

1. *HIU requests* → **New request** (or *Request records (HIU)* on the patient's page). The patient's ABHA must be
   verified.
2. Choose the requesting doctor, the reason, the purpose, the record types and dates → *Send consent request to the
   patient*.
3. **The patient decides**: they sign in with their ABHA address → *Consent requests* → *Approve*, *Only …* (some
   record types) or *Deny*. Staff cannot decide for them.
4. Every hospital that linked records to that ABHA address sends them, encrypted. *HIU requests* shows the progress;
   *Retrieved records* shows the records, a timeline and lab trends. Every view is written to the audit log.
5. The records are deleted on the erase date, or at once if the patient revokes consent.

## Several hospitals

`init_db.py --demo` makes 3 hospitals in one database (defined in `backend\app\demo.py`). Each has its own staff,
doctors and patients, and its own ABDM identity:

- a **HIP ID**, to share its records (`SIM_HIP_CGH`, …)
- an **HIU ID**, to request records from others (`SIM_HIU_CGH`, …)

These appear on *ABDM HIP* and can be changed on *Hospital profile*.

A person has **one ABHA address at every hospital**, as in ABDM, but a different patient ID at each:

| Person | ABHA address | Registered at |
|---|---|---|
| Surya Prakash | `surya@abdm` | CGH, GVH, RMC |
| Ramesh Kumar | `ramesh.kumar@abdm` | CGH, GVH |
| Sita Devi | `sita.devi@abdm` | CGH, RMC |
| Meera Nair | `meera.nair@abdm` | GVH, RMC |
| Arjun Singh / Farhan Ali / Lakshmi Iyer | `arjun.singh@abdm` / `farhan.ali@abdm` / `lakshmi.iyer@abdm` | CGH / GVH / RMC only |

### Add a hospital

```powershell
cd F:\projects\aayushman-bharat\ABDM-main\backend
.\.venv\Scripts\python.exe scripts\add_hospital.py "Sunrise Hospital" SRH srh.admin
```

The arguments are the hospital's name, a short code (2–10 letters or digits; it becomes the patient ID prefix) and the
administrator's username. The script asks for the administrator's password. The new hospital gets the ABDM IDs
`SIM_HIP_SRH` and `SIM_HIU_SRH`, so it can exchange records with the others at once. Then sign in as `srh.admin`,
fill in the *Hospital profile* and add doctors and staff.

### Try an exchange between hospitals

1. Run `scripts\seed_shared_records.py` (records to share), then `scripts\seed_more_patients.py` (patient sign-ins).
2. Sign in as `dr.mehta` (City General) → *HIU requests* → *New request* → patient **Surya Prakash** → all record
   types, from 2024 → *Send consent request to the patient*.
3. Sign out, sign in as `surya@abdm` → *Consent requests* → *Approve*.
4. Sign in as `dr.mehta` again → *Retrieved records* → Surya Prakash: records from Green Valley and Riverside, with
   their source hospital.
5. Sign in as `gvh.hims` → *ABDM HIP* → *Consents*: the consent from City General.

## Helper scripts

Run them from the `backend` folder with `.\.venv\Scripts\python.exe scripts\<name>`.

| Script | What it does |
|---|---|
| `add_hospital.py "Name" CODE admin.username` | Adds a hospital and its first administrator (asks for the password) |
| `reset_password.py <username>` | Sets a new password for any account (asks for it) and signs that account out everywhere |
| `seed_shared_records.py` | Records visits at the demo hospitals through the API, validates the FHIR documents (about 5 minutes), verifies every demo patient's ABHA and links the records. Needs the HL7 validator. Safe to run again |
| `seed_more_patients.py [--skip-validation]` | Adds 100 generated demo patients with visits, and gives **every** patient a sign-in (username = ABHA address, password = `PORTAL_PASSWORD` in the script). Safe to run again |
| `setup_validator.ps1` | Downloads Java 21 and the HL7 FHIR validator into `backend\tools` (run with `powershell -ExecutionPolicy Bypass -File scripts\setup_validator.ps1`) |
| `fhir_conformance.py` | Builds one sample document per ABDM record type and validates it |
| `reseal_records.py` | Re-seals received records after you set or change `RECORD_SEALING_KEY` |

`init_db.py` is in `backend\` itself: `init_db.py` creates or upgrades the database; `init_db.py --demo` also adds the
demo hospitals and accounts. It never changes existing passwords.

## Database, migrations and backups

**Database**: SQLite file `database\hospital.db`, **22 tables**:

| Group | Tables |
|---|---|
| Hospital and accounts | `hospitals`, `roles`, `users`, `user_sessions`, `login_failures`, `doctors`, `audit_logs` |
| Patients | `patients`, `abha_profile_requests` |
| Clinical | `encounters` (consultations), `conditions` (diagnoses), `prescriptions`, `prescription_items` |
| Documents and FHIR | `clinical_documents`, `fhir_records` |
| HIP (sharing) | `hip_patient_links`, `care_contexts`, `hip_consents` |
| HIU (receiving) | `hiu_consent_requests`, `hiu_consent_artefacts`, `hiu_data_requests`, `retrieved_records` |

**Migrations** (`backend\migrations\`) record every change to the database **structure**: new tables and columns,
and removed ones. `init_db.py` runs the ones a database is missing, so an older database is upgraded without losing
its data. Adding patients, doctors, staff or hospitals is ordinary **data**, not structure, and never needs a
migration.

If you change `app\models.py` (for example a new column), create a migration and apply it:

```powershell
cd backend
.\.venv\Scripts\alembic.exe revision --autogenerate -m "add blood group to patients"
# open the new file in migrations\versions and check it, then:
.\.venv\Scripts\python.exe init_db.py
```

**Backups**: the `hospital.backup-*.db` files in `database\` are older copies. To go back to one, **stop the
backend**, copy the current `hospital.db` somewhere safe, copy the backup over `hospital.db`, run
`.\.venv\Scripts\python.exe init_db.py` to bring it up to date, and start the backend again. Its accounts keep the
passwords they had at that time.

## Troubleshooting

| Problem | Cause and fix |
|---|---|
| Backend stops with `jwt_secret Field required` | `backend\.env` is missing or has no `JWT_SECRET`. Copy `.env.example` to `.env` and fill it in ([Installation](#1-backend)) |
| `JWT_SECRET still has the example value` / `must be at least 32 characters` | Make a new secret with the `secrets.token_urlsafe(48)` command and paste it in `.env` |
| `init_db.py`: `Set ADMIN_PASSWORD` / `still has the example value` | Set your own `ADMIN_PASSWORD` in `.env` |
| `[WinError 10048] only one usage of each socket address` | Port 8000 is already in use, usually by a backend that is still running in another window. Close it (Ctrl+C there, or end the `python.exe` in Task Manager), or start on another port (`--port 8001`) and set `$env:ABDM_API_URL` before starting the frontend |
| *Invalid username or password* | Check capitals (`Demo@1234`, not `demo@1234`), Caps Lock, spaces and browser autofill. Staff use their username, patients their ABHA address. A restored older database keeps its old passwords. If you have forgotten one, use `reset_password.py` |
| *Too many failed sign-in attempts* | 5 wrong passwords in 15 minutes. Wait 15 minutes |
| The frontend cannot reach the backend | Start the backend first. If it runs on another port, set `$env:ABDM_API_URL` before `streamlit run` |
| *OCR is not configured* / *API key is invalid* | Add or correct `OCR_SPACE_API_KEY` in `backend\.env`, then restart the backend |
| *HL7 FHIR validator is not installed* | Run `scripts\setup_validator.ps1` |
| Streamlit: *unexpected keyword argument 'width'* | An old global Streamlit started the app. Start it with `.\.venv\Scripts\streamlit.exe` from `frontend\` |
| A change in `.env` has no effect | Restart the backend; `.env` is only read at start-up |

## Security

| Area | How |
|---|---|
| Sign-in | Passwords stored as scrypt hashes. Sessions are server-side, carried in an `HttpOnly`, `SameSite=Strict` cookie with a CSRF token, or a Bearer token for API clients. Sessions end after 30 minutes unused; a password change, reset, role change or deactivation ends all of the user's sessions |
| Wrong passwords | Limits in 15 minutes: 5 per username and computer, 20 per computer, 50 per username → *Too many failed sign-in attempts* |
| Permissions | Every API call checks a permission, and every lookup is limited to the user's own hospital |
| Consent | Only the patient can approve, deny or revoke. A hospital shares only records inside a granted, unexpired consent. Received records are deleted on the erase date or when consent is revoked |
| Encryption | Records travel encrypted between hospitals (ECDH Curve25519 + HKDF + AES-GCM, the ABDM method). Received records are stored sealed (AES-GCM) with `RECORD_SEALING_KEY` |
| Uploads | Allowed file types only, content checked, size limit, random storage names |
| Logs | The audit log stores who did what and when, with IDs and field names but not patient details |
| Secrets | Only in `backend\.env`, which is never uploaded. Example secrets are refused |
| HTTP | `nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Cache-Control: no-store` and a strict `Content-Security-Policy` on the API |

## Flow diagrams

The diagrams use [Mermaid](https://mermaid.js.org/). GitHub and VS Code (with a Mermaid extension) draw them as
pictures.

### System overview

```mermaid
flowchart TB
    UI["Streamlit app (frontend/)<br/>http://localhost:8501"]
    UI -- "HTTP /api" --> API

    subgraph Backend["FastAPI backend (backend/app) · http://localhost:8000"]
        API["routers/<br/>auth · patients · consultations · prescriptions<br/>doctors · staff · hospital · dashboard"]
        OCR["ocr/<br/>OCR.space + rules"]
        FHIR["fhir.py<br/>FHIR documents + validation"]
        ABDM["hip.py (share) · hiu.py (receive)<br/>simulated ABDM · encryption · sealing"]
    end
    API --> OCR & FHIR & ABDM

    DB[("SQLite<br/>database/hospital.db")]
    API & FHIR & ABDM --> DB
    OCR --> OCRS["OCR.space (internet)"]
    FHIR --> VAL["HL7 validator (Java, backend/tools)<br/>+ tx.fhir.org"]
```

### A patient's visit

```mermaid
flowchart TD
    REG["Register patient<br/>(duplicate check, optional ABHA)"] --> VER{"ABHA given?"}
    VER -- yes --> V2["Health info staff verify it<br/>(ABDM HIP)"]
    VER -- no --> CON
    V2 --> CON["Doctor: consultation (draft)<br/>vitals, diagnoses, plan"]
    CON --> FIN["Finalize (locked)"]
    CON --> RX["Prescription: draft → submit → doctor approves"]
    FIN & RX --> HIST["Medical history"]
    FIN & RX --> FH["FHIR record → Validate"]
    FH --> LINK["Link to ABHA (ABDM HIP)<br/>→ can be shared"]
```

### Document OCR

```mermaid
flowchart TD
    UP["Upload PDF / scan / photo / DOCX / TXT"] --> CHK["Checks: file type, content, size"]
    CHK --> READ["OCR.space reads PDF/images<br/>DOCX/TXT read directly"]
    READ --> RULES["Rules split the text into fields"]
    RULES --> REV["Staff review: accept / edit / reject marked fields"]
    REV --> SUB["Submit for approval"] --> DOC{"Doctor approves?"}
    DOC -- "no (reason)" --> REV
    DOC -- yes --> FH["FHIR record"]
```

### Getting records from another hospital

```mermaid
sequenceDiagram
    autonumber
    actor D as Doctor (City General)
    participant H as City General (HIU)
    participant CM as Simulated ABDM consent manager
    actor P as Patient (ABHA sign-in)
    participant X as Other hospitals (HIP)

    D->>H: HIU requests → New request (patient, reason, record types)
    H->>CM: consent request
    P->>CM: Consent requests → Approve / Only … / Deny
    CM->>X: consent + request for the records
    X->>X: only linked records inside the consent
    X->>H: records, encrypted (ECDH + AES-GCM)
    H->>H: decrypt, check, store sealed
    D->>H: Retrieved records (every view audited)
    Note over H: Deleted on the erase date, or when the patient revokes
```

### Record states

```mermaid
stateDiagram-v2
    direction LR
    [*] --> draft
    draft --> pending_approval: submit
    pending_approval --> approved: doctor approves
    pending_approval --> rejected: doctor returns (reason)
    rejected --> pending_approval: fix + submit again
    draft --> cancelled
    approved --> [*]
```

Consultations skip the approval step: *Finalize* moves them from draft straight to approved.

## Simulation and limitations

- **ABDM is simulated, always.** The gateway, consent manager and ABHA app are simulated inside the backend
  (`hip.py`, `hiu.py`). The hospitals in this database really exchange encrypted records with each other, but there
  is no connection to the real ABDM sandbox or production servers, and no NHA credentials are used.
- **Patients approve in this app**, by signing in with their ABHA address, instead of in a real ABHA mobile app.
- **No ABHA creation or OTP login.** ABHA addresses are checked against the simulated ABHA accounts (the demo people
  and any account made with *Simulator: ABHA account*).
- **No patients list page.** Patients are opened from the dashboard, from consultations and prescriptions, or with the
  patient search in several pages.
- **OCR sends the uploaded file to OCR.space**, a service on the internet. The free plan allows files up to 1 MB and
  PDFs up to 3 pages, and no WEBP. Messy handwriting needs more correction during review.
- **HL7 validation is slow** (about a minute per document) and needs Java (`setup_validator.ps1`).
- **Medicines are text only** (no drug codes). ICD-10 display names need the code server (`FHIR_TX_SERVER`).
- **Without `RECORD_SEALING_KEY`**, received records are sealed with a key made from `JWT_SECRET`, so changing
  `JWT_SECRET` would make them unreadable. Set `RECORD_SEALING_KEY` and run `reseal_records.py` to avoid that.
- **SQLite** is used by default: fine for one computer; use PostgreSQL (`DATABASE_URL`) for many users.
- **No automated tests** are included in this copy of the project.
