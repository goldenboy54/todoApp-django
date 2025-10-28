# koboApi/transformer.py
from datetime import datetime
from dateutil import parser as dtparse

def _to_bool(x):
    if x is None: return None
    s = str(x).strip().lower()
    if s in {"true","yes","1","y"}: return True
    if s in {"false","no","0","n"}: return False
    return None

def _norm_gender(x):
    if not x: return None
    s = str(x).strip().lower()
    return {"m":"male","male":"male","f":"female","female":"female"}.get(s, s)

def _norm_vote(x):
    if not x: return None
    s = str(x).strip().lower()
    return {"i":"i","ii":"ii","iii":"iii","iv":"iv","v":"v"}.get(s, s)

def _age_band(age):
    if age is None: return None
    a = int(age)
    if a < 18: return "<18"
    if a <= 24: return "18-24"
    if a <= 34: return "25-34"
    if a <= 44: return "35-44"
    if a <= 54: return "45-54"
    if a <= 64: return "55-64"
    return "65+"

def transform_one(r: dict) -> dict:
    # Geo
    lat, lon = None, None
    geo = r.get("_geolocation") or r.get("_geolocation".lower())
    if isinstance(geo, list) and len(geo) >= 2:
        lat, lon = geo[0], geo[1]

    # Timestamp
    submitted_at = dtparse.parse(r["_submission_time"]) if r.get("_submission_time") else None

    # Age
    raw_age = r.get("main_block/q2_age")
    try:
        age = int(raw_age) if raw_age not in (None, "",) else None
    except Exception:
        age = None

    # Name (title-case)
    name = (r.get("main_block/q1_name") or "").strip().title() or None

    row = {
        "submission_id":    r.get("_id"),
        "form_uuid":        r.get("formhub/uuid"),
        "instance_uuid":    r.get("_uuid"),
        "instance_id_meta": r.get("meta/instanceID"),
        "xform_id":         r.get("_xform_id_string"),
        "form_version":     r.get("__version__"),

        "consent":          _to_bool(r.get("intro/consent")),
        "access_code":      r.get("access_code_credentials/access_code"),
        "access_code_valid":_to_bool(r.get("access_code_credentials/valid_code")),

        "respondent_name":  name,
        "respondent_age":   age,
        "respondent_gender":_norm_gender(r.get("main_block/q3_gender")),
        "vote_choice":      _norm_vote(r.get("main_block/q4_vote")),

        "status":           r.get("_status"),
        "submitted_at":     submitted_at,
        "lat":              lat,
        "lon":              lon,
        "submitted_by":     r.get("_submitted_by"),

        "age_band":         _age_band(age),
        "submitted_date":   submitted_at.date() if submitted_at else None,

        "raw_payload":      r,
    }

    # Example governance: if you must gate by consent for analytics,
    # you can decide to skip LOAD when consent is False (do it in the view).
    return row
