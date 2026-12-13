"""Add a hospital and its first administrator.

    python scripts\\add_hospital.py "Sunrise Hospital" SRH srh.admin

The administrator then signs in, fills in the Hospital profile and adds doctors and staff. The hospital gets
simulated ABDM IDs (SIM_HIP_<code> / SIM_HIU_<code>), so it can share records with the other hospitals at once.
"""
import getpass
import os
import re
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
os.chdir(BACKEND)
sys.path.insert(0, str(BACKEND))

from sqlalchemy import func, select

from app.database import SessionLocal
from app.models import Hospital, User
from init_db import seed


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    name, code, admin = sys.argv[1].strip(), sys.argv[2].strip().upper(), sys.argv[3].strip().lower()
    if not re.fullmatch(r"[A-Z0-9]{2,10}", code):
        sys.exit("The hospital code must be 2-10 letters or digits, e.g. SRH")
    with SessionLocal() as db:
        if db.scalar(select(Hospital.id).where(func.upper(Hospital.code) == code)):
            sys.exit(f"A hospital with code {code} already exists")
        if db.scalar(select(User.id).where(User.username == admin)):
            sys.exit(f"The username {admin} is already taken")
        password = getpass.getpass(f"Password for {admin}: ")
        if len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
            sys.exit("Use at least 8 characters with letters and digits")
        if getpass.getpass("Type it again: ") != password:
            sys.exit("The two entries differ")
        hospital = seed(db, name, code, admin, password)
        hospital.abdm_hip_id, hospital.abdm_hiu_id = f"SIM_HIP_{code}", f"SIM_HIU_{code}"
        db.commit()
    print(f"Sign in as {admin} to set up {name} ({code}).")


if __name__ == "__main__":
    main()
