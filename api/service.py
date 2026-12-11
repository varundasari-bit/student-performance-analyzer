"""Validation and application services exposed through the HTTP API."""
from datetime import date
from uuid import uuid4
from database import db

class APIError(Exception):
    pass

def get_state():
    profiles = db.get_students()
    return {"settings": db.get_settings(), "profile": profiles[0] if profiles else None}

def create_profile(payload):
    if db.get_students():
        raise APIError("This app supports one personal student profile.")
    name = _profile_name(payload)
    profile = {"id": str(uuid4()), "name": name, "assessments": []}
    try:
        db.insert_student(profile["id"], name)
    except Exception as error:
        raise APIError("Could not save this profile.") from error
    return profile

def update_profile(payload):
    profiles = db.get_students()
    if not profiles:
        raise APIError("Save your profile first.")
    name = _profile_name(payload)
    try:
        db.update_student(profiles[0]["id"], name)
    except Exception as error:
        raise APIError("Could not update your profile name.") from error
    profiles[0]["name"] = name
    return profiles[0]

def _profile_name(payload):
    name = str(payload.get("name", "")).strip()
    if not name or len(name) > 60:
        raise APIError("Enter a name of 1 to 60 characters.")
    return name

def update_settings(payload):
    subjects = payload.get("subjects")
    if not isinstance(subjects, list) or not 1 <= len(subjects) <= 20:
        raise APIError("Choose between 1 and 20 subjects.")
    clean = []
    for item in subjects:
        name = str(item.get("name", "")).strip()
        weight = _number(item.get("weight"), "Subject weight")
        if not name or len(name) > 40 or weight <= 0:
            raise APIError("Every subject needs a name and a positive weight.")
        clean.append({"name": name, "weight": weight})
    if len({x["name"].casefold() for x in clean}) != len(clean):
        raise APIError("Subject names must be unique.")
    advanced = _number(payload.get("advanced"), "Advanced boundary")
    proficient = _number(payload.get("proficient"), "Proficient boundary")
    developing = _number(payload.get("developing"), "Developing boundary")
    pass_mark = _number(payload.get("passMark"), "Pass mark")
    if not 0 <= developing < proficient < advanced <= 100:
        raise APIError("Grade boundaries must descend within 0–100.")
    if not 0 <= pass_mark <= 100:
        raise APIError("Pass mark must be between 0 and 100.")
    settings = {"subjects": clean, "advanced": advanced, "proficient": proficient,
                "developing": developing, "passMark": pass_mark}
    db.save_settings(settings)
    return settings

def add_assessment(payload):
    profiles = db.get_students()
    if not profiles:
        raise APIError("Save your profile first.")
    try:
        assessment_date = date.fromisoformat(str(payload.get("date", ""))).isoformat()
    except ValueError:
        raise APIError("Choose a valid assessment date.") from None
    marks = payload.get("marks")
    settings = db.get_settings()
    if not isinstance(marks, list) or len(marks) != len(settings["subjects"]):
        raise APIError("Enter one mark for each subject.")
    subjects = []
    for subject, mark in zip(settings["subjects"], marks):
        value = _number(mark, f"{subject['name']} mark")
        if value > 100:
            raise APIError("Marks must be between 0 and 100.")
        subjects.append({"name": subject["name"], "weight": subject["weight"], "mark": value})
    record = {"date": assessment_date, "subjects": subjects}
    db.insert_assessment(str(uuid4()), profiles[0]["id"], assessment_date, subjects)
    return record

def _number(value, label):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise APIError(f"{label} must be a number.") from None
    if not 0 <= number <= 100:
        raise APIError(f"{label} must be between 0 and 100.")
    return number
