"""A doctor's own profile: their details and the hospital they work at (read-only)."""
import streamlit as st

import api
from ui import load, user


def details(rows: list[tuple[str, str | None]]) -> None:
    for label, value in rows:
        left, right = st.columns([1, 2])
        left.caption(label)
        right.markdown(value or "—")


u = user()
if not u.get("doctor_id"):
    st.info("This sign-in is not linked to a doctor record yet. Ask your hospital administrator to link it.",
            icon=":material/info:")
    st.stop()

doctor = load(lambda: api.get(f"/doctors/{u['doctor_id']}"))
hospital = load(lambda: api.get("/hospital"))

left, right = st.columns(2)
with left, st.container(border=True):
    st.markdown(f"**:material/medical_services: {doctor['full_name']}**")
    details([("Registration number", doctor["registration_number"]), ("HPR ID", doctor.get("hpr_id")),
             ("Specialization", doctor.get("specialization")), ("Qualification", doctor.get("qualification")),
             ("Department", doctor.get("department")), ("Phone", doctor.get("phone")), ("Email", doctor.get("email")),
             ("Username", u["username"])])

with right, st.container(border=True):
    st.markdown("**:material/local_hospital: Linked hospital**")
    place = ", ".join(p for p in (hospital.get("address"), hospital.get("city"), hospital.get("state"),
                                  hospital.get("pincode")) if p)
    details([("Hospital", hospital["name"]), ("Code", hospital["code"]),
             ("Facility type", hospital.get("facility_type")), ("Address", place), ("Phone", hospital.get("phone")),
             ("Email", hospital.get("email"))])
