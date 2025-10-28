# koboApi/models.py
from django.db import models

class KoboSubmission(models.Model):
    submission_id     = models.BigIntegerField(primary_key=True)  # _id from Kobo
    form_uuid         = models.UUIDField(null=True, blank=True)
    instance_uuid     = models.UUIDField(null=True, blank=True)
    instance_id_meta  = models.TextField(null=True, blank=True)
    xform_id          = models.TextField(null=True, blank=True)
    form_version      = models.TextField(null=True, blank=True)

    consent           = models.BooleanField(null=True, blank=True)
    access_code       = models.TextField(null=True, blank=True)
    access_code_valid = models.BooleanField(null=True, blank=True)

    respondent_name   = models.TextField(null=True, blank=True)
    respondent_age    = models.SmallIntegerField(null=True, blank=True)
    respondent_gender = models.CharField(max_length=16, null=True, blank=True)  # 'male','female','other'
    vote_choice       = models.CharField(max_length=16, null=True, blank=True)

    status            = models.TextField(null=True, blank=True)
    submitted_at      = models.DateTimeField(null=True, blank=True)
    lat               = models.FloatField(null=True, blank=True)
    lon               = models.FloatField(null=True, blank=True)
    submitted_by      = models.TextField(null=True, blank=True)

    # enrichment
    age_band          = models.CharField(max_length=16, null=True, blank=True)
    submitted_date    = models.DateField(null=True, blank=True)

    # optional lineage for auditing/debugging (holds raw Kobo JSON)
    raw_payload       = models.JSONField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["submitted_at"]),
            models.Index(fields=["submitted_date"]),
            models.Index(fields=["respondent_gender"]),
            models.Index(fields=["vote_choice"]),
            models.Index(fields=["access_code"]),
        ]
        db_table = "kobo_submissions"
