import unittest
from unittest.mock import MagicMock, patch
import json
import main

class TestMahjongAI(unittest.TestCase):

    def test_clean_json_string(self):
        # Normal JSON
        self.assertEqual(main.clean_json_string('{"a": 1}'), '{"a": 1}')
        # Markdown JSON
        self.assertEqual(main.clean_json_string('```json\n{"a": 1}\n```'), '{"a": 1}')
        # Markdown without json
        self.assertEqual(main.clean_json_string('```\n{"a": 1}\n```'), '{"a": 1}')
        # With whitespace
        self.assertEqual(main.clean_json_string('  ```json\n{"a": 1}\n```  '), '{"a": 1}')

    @patch('main.genai')
    def test_analyze_mahjong_success(self, mock_genai):
        # Ensure HAS_GENAI_LIB is True
        original_val = main.HAS_GENAI_LIB
        main.HAS_GENAI_LIB = True
        self.addCleanup(lambda: setattr(main, 'HAS_GENAI_LIB', original_val))

        # Setup mock
        mock_model = MagicMock()
        mock_genai.GenerativeModel.return_value = mock_model

        expected_response = {
            "status": "success",
            "detected_tiles": ["一萬"],
            "hand_state": "Waiting",
            "strategies": [],
            "analysis": "Good hand"
        }

        mock_response = MagicMock()
        mock_response.text = json.dumps(expected_response)
        mock_model.generate_content.return_value = mock_response

        # Call function
        api_key = "fake_key"
        image = MagicMock() # Mock image
        result = main.analyze_mahjong(image, api_key)

        # Assertions
        mock_genai.configure.assert_called_with(api_key=api_key)
        mock_genai.GenerativeModel.assert_called_with('gemini-3-flash-preview')
        mock_model.generate_content.assert_called()
        self.assertEqual(result, expected_response)

    @patch('main.genai')
    def test_analyze_mahjong_api_error(self, mock_genai):
        # Ensure HAS_GENAI_LIB is True
        original_val = main.HAS_GENAI_LIB
        main.HAS_GENAI_LIB = True
        self.addCleanup(lambda: setattr(main, 'HAS_GENAI_LIB', original_val))

        # Setup mock to raise exception
        mock_genai.configure.side_effect = Exception("API Error")

        # Call function
        api_key = "fake_key"
        image = MagicMock()
        result = main.analyze_mahjong(image, api_key)

        # Assertions
        self.assertIn("error", result)
        self.assertIn("API Error", result["error"])

    def test_analyze_mahjong_no_lib(self):
        # Simulate library missing
        original_val = main.HAS_GENAI_LIB
        main.HAS_GENAI_LIB = False
        try:
            result = main.analyze_mahjong(MagicMock(), "key")
            self.assertEqual(result, {"error": "系統缺少 google-generativeai 套件，請檢查 requirements.txt"})
        finally:
            main.HAS_GENAI_LIB = original_val

if __name__ == '__main__':
    unittest.main()
