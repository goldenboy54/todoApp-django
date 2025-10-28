
# Create your views here.

import json
import logging
import requests

from django.conf import settings
from django.shortcuts import render

logger = logging.getLogger(__name__)


def kobo_home(request):
    """
    Fetch KoboToolbox submissions for an asset and render them.
    Reads:
      settings.KOBO_BASE_URL
      settings.KOBO_TOKEN
      settings.KOBO_ASSET_UID

    Returns a rendered page with a preview of submissions.
    """
    base_url = getattr(settings, "KOBO_BASE_URL", "https://kf.kobotoolbox.org")
    token = getattr(settings, "KOBO_TOKEN", None)
    asset_uid = getattr(settings, "KOBO_ASSET_UID", None)

    if not token or not asset_uid:
        error = "KOBO_TOKEN and KOBO_ASSET_UID must be configured in settings or via environment variables."
        return render(request, "koboApi/kobo_error.html", {"error": error})

    endpoint = f"{base_url.rstrip('/')}/api/v2/assets/{asset_uid}/data/"

    headers = {
        "Authorization": f"Token {token}",
        "Accept": "application/json",
    }

    params = {
        "format": "json",
        "limit": 100  # initial page size; you can increase and handle pagination
    }

    submissions = []
    try:
        resp = requests.get(endpoint, headers=headers, params=params, timeout=10)
        resp.raise_for_status()
        payload = resp.json()
        # Kobo typically returns paginated data: {'results': [...], 'next': 'url', ...}
        if isinstance(payload, dict) and "results" in payload:
            submissions = payload.get("results", [])
            # If you want to follow pagination automatically, follow payload.get('next') in a loop.
        elif isinstance(payload, list):
            submissions = payload
        else:
            # unknown shape — try to display payload
            submissions = [payload]
    except requests.RequestException as exc:
        logger.exception("Error fetching Kobo submissions")
        return render(request, "koboApi/kobo_error.html", {"error": str(exc)})

    # Prepare pretty JSON strings for safe display in template
    submissions_pretty = []
    for item in submissions:
        try:
            submissions_pretty.append(json.dumps(item, indent=2, ensure_ascii=False))
        except Exception:
            submissions_pretty.append(str(item))

    context = {"submissions": submissions_pretty, "count": len(submissions)}
    return render(request, "koboApi/kobo_home.html", context)