from django.test import TestCase, override_settings
from django.urls import reverse
from unittest.mock import patch, Mock


class KoboHomeViewTests(TestCase):
    @override_settings(KOBO_BASE_URL="https://kf.kobotoolbox.org", KOBO_TOKEN="fake", KOBO_ASSET_UID="asset123")
    @patch("koboApi.views.requests.get")
    def test_kobo_home_renders_submissions(self, mock_get):
        # Mock an example Kobo paginated response
        mock_resp = Mock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = {"results": [{"foo": "bar"}], "next": None}
        mock_get.return_value = mock_resp

        resp = self.client.get(reverse("koboApi:kobo_home"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Submission #1")
        self.assertContains(resp, '"foo": "bar"')