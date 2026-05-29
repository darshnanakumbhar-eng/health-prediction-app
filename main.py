from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from sqlalchemy.orm import Session

import models
from database import engine, SessionLocal

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Static folder
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")


# Database session
def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


# AI remarks function
def generate_remarks(glucose, haemoglobin, cholesterol):

    remarks = []

    if glucose > 125:
        remarks.append("Possible diabetes risk")

    if haemoglobin < 12:
        remarks.append("Low haemoglobin")

    if cholesterol > 200:
        remarks.append("High cholesterol")

    if not remarks:
        return "Health values are normal"

    return ", ".join(remarks)


# Home Page
@app.get("/", response_class=HTMLResponse)
def home(request: Request):

    db = SessionLocal()

    patients = db.query(models.Patient).all()

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "patients": patients
        }
    )


# Add Patient
@app.post("/add")
def add_patient(
    full_name: str = Form(...),
    email: str = Form(...),
    glucose: float = Form(...),
    haemoglobin: float = Form(...),
    cholesterol: float = Form(...)
):

    db = SessionLocal()

    remarks = generate_remarks(
        glucose,
        haemoglobin,
        cholesterol
    )

    patient = models.Patient(
        full_name=full_name,
        email=email,
        glucose=glucose,
        haemoglobin=haemoglobin,
        cholesterol=cholesterol,
        remarks=remarks
    )

    db.add(patient)

    db.commit()

    db.close()

    return RedirectResponse("/", status_code=303)


# Delete Patient
@app.get("/delete/{patient_id}")
def delete_patient(patient_id: int):

    db = SessionLocal()

    patient = db.query(models.Patient).filter(
        models.Patient.id == patient_id
    ).first()

    db.delete(patient)

    db.commit()

    db.close()

    return RedirectResponse("/", status_code=303)