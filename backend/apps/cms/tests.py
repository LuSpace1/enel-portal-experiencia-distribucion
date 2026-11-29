from unittest.mock import patch

from django.test import TestCase, override_settings

from apps.cms.services import create_media


class MediaStorageTests(TestCase):
    def _create_media(self):
        return create_media(
            file_bytes=b"imagen-de-prueba",
            mime_type="image/webp",
            width=100,
            height=100,
            checksum="checksum",
            original_name="imagen.webp",
            alt="Prueba",
            user=None,
        )

    @override_settings(USE_S3=False)
    def test_local_media_uses_database(self):
        asset = self._create_media()

        self.assertEqual(asset.storage_backend, "database")
        self.assertEqual(bytes(asset.file), b"imagen-de-prueba")
        self.assertEqual(asset.storage_key, "")

    @override_settings(USE_S3=True, S3_MEDIA_PREFIX="mvp/cms")
    @patch("apps.cms.services.default_storage.save")
    def test_s3_media_uses_storage_key(self, save):
        save.return_value = "mvp/cms/imagen.webp"
        asset = self._create_media()

        self.assertEqual(asset.storage_backend, "s3")
        self.assertIsNone(asset.file)
        self.assertTrue(asset.storage_key.startswith("mvp/cms/"))
        self.assertTrue(asset.storage_key.endswith(".webp"))
        save.assert_called_once()
