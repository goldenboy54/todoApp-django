# koboApi/views.py
import json
import logging
import requests

from django.conf import settings
from django.db import transaction, connections
from django.shortcuts import render

from .models import KoboSubmission
from .transformer import transform_one

logger = logging.getLogger(__name__)

def _fetch_kobo_page(url, headers, params=None, timeout=15):
    resp = requests.get(url, headers=headers, params=params or {}, timeout=timeout)
    resp.raise_for_status()
    payload = resp.json()
    if isinstance(payload, dict) and "results" in payload:
        return payload["results"], payload.get("next")
    elif isinstance(payload, list):
        return payload, None
    else:
        return [payload], None

def kobo_home(request):
    """
    Extract (Kobo API) -> Transform (clean/enrich) -> Load (DB UPSERT) -> Render preview
    """
    base_url = getattr(settings, "KOBO_BASE_URL", "https://kf.kobotoolbox.org")
    token    = getattr(settings, "KOBO_TOKEN", None)
    asset_uid= getattr(settings, "KOBO_ASSET_UID", None)

    if not token or not asset_uid:
        error = "KOBO_TOKEN and KOBO_ASSET_UID must be configured in settings or env."
        return render(request, "koboApi/kobo_error.html", {"error": error})

    endpoint = f"{base_url.rstrip('/')}/api/v2/assets/{asset_uid}/data/"
    headers = {"Authorization": f"Token {token}", "Accept": "application/json"}

    # --- EXTRACT ---
    all_raw = []
    created, updated = 0, 0

    try:
        url = endpoint
        params = {"format": "json", "limit": 100}
        while url:
            batch, nxt = _fetch_kobo_page(url, headers, params=params)
            all_raw.extend(batch)
            url, params = (nxt, None) if nxt else (None, None)
    except requests.RequestException as exc:
        logger.exception("Error fetching Kobo submissions")
        return render(request, "koboApi/kobo_error.html", {"error": str(exc)})

    # --- TRANSFORM ---
    transformed = []
    for r in all_raw:
        try:
            row = transform_one(r)
            # Optional consent gate:
            # if row["consent"] is False: continue
            transformed.append(row)
        except Exception as e:
            logger.warning("Transform error for record _id=%s: %s", r.get("_id"), e)

    # --- LOAD (UPSERT) ---
    # Path A: Fast path for Django 4.1+ (bulk upsert)
    bulk_upsert_supported = hasattr(KoboSubmission.objects, "bulk_create")

    if bulk_upsert_supported:
        try:
            with transaction.atomic():
                objs = [KoboSubmission(**row) for row in transformed if row.get("submission_id")]
                # Use update_or_create for each object
                for obj in objs:
                    KoboSubmission.objects.update_or_create(
                        submission_id=obj.submission_id,
                        defaults={
                            'form_uuid': obj.form_uuid,
                            'instance_uuid': obj.instance_uuid,
                            'instance_id_meta': obj.instance_id_meta,
                            'xform_id': obj.xform_id,
                            'form_version': obj.form_version,
                            'consent': obj.consent,
                            'access_code': obj.access_code,
                            'access_code_valid': obj.access_code_valid,
                            'respondent_name': obj.respondent_name,
                            'respondent_age': obj.respondent_age,
                            'respondent_gender': obj.respondent_gender,
                            'vote_choice': obj.vote_choice,
                            'status': obj.status,
                            'submitted_at': obj.submitted_at,
                            'lat': obj.lat,
                            'lon': obj.lon,
                            'submitted_by': obj.submitted_by,
                            'age_band': obj.age_band,
                            'submitted_date': obj.submitted_date,
                            'raw_payload': obj.raw_payload,
                        }
                    )
                created_or_updated = len(objs)
        except TypeError:
            # Django < 4.1 fallback to per-row upserts
            created_or_updated = _rowwise_upsert(transformed)
    else:
        created_or_updated = _rowwise_upsert(transformed)

    # --- RENDER PREVIEW (same as your original, with a summary) ---
    submissions_pretty = []
    for item in all_raw[:100]:  # show only first 100 for the page
        try:
            submissions_pretty.append(json.dumps(item, indent=2, ensure_ascii=False))
        except Exception:
            submissions_prety.append(str(item))

    context = {
        "submissions": submissions_pretty,
        "count": len(all_raw),
        "loaded_count": created_or_updated,
        "note": "Fetched, transformed, and loaded into kobo_submissions.",
    }
    return render(request, "koboApi/kobo_home.html", context)

def _rowwise_upsert(rows):
    """Fallback when bulk upsert is unavailable: update_or_create per row."""
    created, updated = 0, 0
    for row in rows:
        sid = row.get("submission_id")
        if not sid:
            continue
        defaults = row.copy()
        defaults.pop("submission_id", None)
        obj, was_created = KoboSubmission.objects.update_or_create(
            submission_id=sid, defaults=defaults
        )
        if was_created: created += 1
        else: updated += 1
    return created + updated
