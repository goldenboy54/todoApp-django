import os, requests, math
from sqlalchemy import create_engine, text
from datetime import datetime
from dateutil import parser as dtparse

ENGINE = create_engine(os.environ["POSTGRES_URL"])  # e.g. postgresql+psycopg2://user:pass@host/db
KOBO_URL = "https://kf.kobotoolbox.org/api/v2/assets/<ASSET_ID>/data.json"
KOBO_TOKEN = os.environ["KOBO_TOKEN"]

def to_bool(x):
    if x is None: return None
    s = str(x).strip().lower()
    return True if s in {"true","yes","1","y"} else (False if s in {"false","no","0","n"} else None)

def norm_gender(x):
    if not x: return None
    s = str(x).strip().lower()
    return {"m":"male","male":"male","f":"female","female":"female"}.get(s, s)

def norm_vote(x):
    if not x: return None
    s = str(x).strip().lower()
    return {"i":"i","ii":"ii","iii":"iii","iv":"iv","v":"v"}.get(s, s)

def age_band(age):
    if age is None: return None
    a = int(age)
    return "<18" if a<18 else "18-24" if a<=24 else "25-34" if a<=34 else "35-44" if a<=44 else "45-54" if a<=54 else "55-64" if a<=64 else "65+"

def transform(r):
    # flatten & cast
    submitted_at = dtparse.parse(r.get("_submission_time")) if r.get("_submission_time") else None
    age = None
    try: age = int(r.get("main_block/q2_age")) if r.get("main_block/q2_age") not in (None,"") else None
    except: pass

    lat, lon = None, None
    if isinstance(r.get("_geolocation"), list) and len(r["_geolocation"]) >= 2:
        lat, lon = r["_geolocation"][0], r["_geolocation"][1]

    name = (r.get("main_block/q1_name") or "").strip().title() or None

    return {
        "submission_id": r.get("_id"),
        "form_uuid": r.get("formhub/uuid"),
        "instance_uuid": r.get("_uuid"),
        "instance_id_meta": r.get("meta/instanceID"),
        "xform_id": r.get("_xform_id_string"),
        "form_version": r.get("__version__"),
        "consent": to_bool(r.get("intro/consent")),
        "access_code": r.get("access_code_credentials/access_code"),
        "access_code_valid": to_bool(r.get("access_code_credentials/valid_code")),
        "respondent_name": name,
        "respondent_age": age,
        "respondent_gender": norm_gender(r.get("main_block/q3_gender")),
        "vote_choice": norm_vote(r.get("main_block/q4_vote")),
        "status": r.get("_status"),
        "submitted_at": submitted_at,
        "lat": lat, "lon": lon,
        "submitted_by": r.get("_submitted_by"),
        "age_band": age_band(age),
        "submitted_date": submitted_at.date() if submitted_at else None,
        "raw_payload": r,  # keep lineage
    }

UPSERT_SQL = """
INSERT INTO kobo_submissions (
  submission_id, form_uuid, instance_uuid, instance_id_meta, xform_id, form_version,
  consent, access_code, access_code_valid, respondent_name, respondent_age,
  respondent_gender, vote_choice, status, submitted_at, lat, lon, submitted_by,
  age_band, submitted_date
) VALUES (
  :submission_id, :form_uuid, :instance_uuid, :instance_id_meta, :xform_id, :form_version,
  :consent, :access_code, :access_code_valid, :respondent_name, :respondent_age,
  :respondent_gender, :vote_choice, :status, :submitted_at, :lat, :lon, :submitted_by,
  :age_band, :submitted_date
)
ON CONFLICT (submission_id) DO UPDATE SET
  form_uuid=EXCLUDED.form_uuid,
  instance_uuid=EXCLUDED.instance_uuid,
  instance_id_meta=EXCLUDED.instance_id_meta,
  xform_id=EXCLUDED.xform_id,
  form_version=EXCLUDED.form_version,
  consent=EXCLUDED.consent,
  access_code=EXCLUDED.access_code,
  access_code_valid=EXCLUDED.access_code_valid,
  respondent_name=EXCLUDED.respondent_name,
  respondent_age=EXCLUDED.respondent_age,
  respondent_gender=EXCLUDED.respondent_gender,
  vote_choice=EXCLUDED.vote_choice,
  status=EXCLUDED.status,
  submitted_at=EXCLUDED.submitted_at,
  lat=EXCLUDED.lat, lon=EXCLUDED.lon,
  submitted_by=EXCLUDED.submitted_by,
  age_band=EXCLUDED.age_band,
  submitted_date=EXCLUDED.submitted_date;
"""

def run():
    headers = {"Authorization": f"Token {KOBO_TOKEN}"}
    url = KOBO_URL
    with ENGINE.begin() as cx:
        while url:
            resp = requests.get(url, headers=headers, timeout=60)
            resp.raise_for_status()
            data = resp.json()
            for r in data.get("results", []):
                row = transform(r)
                cx.execute(text(UPSERT_SQL), row)
            url = data.get("next")  # Kobo pagination

if __name__ == "__main__":
    run()
