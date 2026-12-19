import unittest
from unittest.mock import patch

import translate


class TranslationFallbackTests(unittest.TestCase):
    def test_missing_model_uses_dictionary_fallback(self):
        with patch.object(translate, "MODEL_PATH", "missing-model-directory"):
            result = translate.hybrid_translate("zzqv unlisted phrase")

        self.assertEqual(result, "zzqv unlisted phrase")


if __name__ == "__main__":
    unittest.main()
