
import unittest
from unittest.mock import patch, Mock

from main import analyze_repository


class TestRepositoryAnalyzer(unittest.TestCase):

    @patch("main.requests.get")
    def test_repository_analysis(self, mock_get):
        repository = Mock()
        repository.status_code = 200
        repository.json.return_value = {
            "full_name": "example/project",
            "description": "Test project",
            "license": {"key": "mit"},
            "has_issues": True,
            "stargazers_count": 10,
            "forks_count": 2,
        }

        readme = Mock()
        readme.status_code = 200

        mock_get.side_effect = [repository, readme]

        result = analyze_repository("example", "project")

        self.assertEqual(result["repository"], "example/project")
        self.assertTrue(result["checks"]["README"])
        self.assertTrue(result["checks"]["License"])

    @patch("main.requests.get")
    def test_repository_not_found(self, mock_get):
        response = Mock()
        response.status_code = 404
        mock_get.return_value = response

        result = analyze_repository("unknown", "missing")

        self.assertIn("error", result)


if __name__ == "__main__":
    unittest.main()
