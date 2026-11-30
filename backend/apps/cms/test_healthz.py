from django.test import Client, TestCase


class HealthzTests(TestCase):
    def test_healthz_responde_ok_sin_autenticacion(self):
        response = Client().get("/healthz/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"status": "ok", "service": "enel-portal-experiencia-distribucion"},
        )
