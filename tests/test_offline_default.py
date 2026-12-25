import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from app.ai import llm_analysis
from app.domain.models import DecisionInput
from app.main import EXAMPLE_DECISION, build_parser, run


class OfflineDefaultTests(unittest.TestCase):
    def test_api_key_alone_never_enables_online_explanations(self):
        with TemporaryDirectory() as temporary, patch.dict(
            os.environ, {"OPENAI_API_KEY": "test-key"}
        ), patch.object(llm_analysis, "call_llm") as api:
            root = Path(temporary)
            report = root / "report.txt"
            run(DecisionInput(**EXAMPLE_DECISION), str(root / "decisions.db"), str(report))

            api.assert_not_called()
            self.assertTrue(report.is_file())

    def test_command_line_requires_explicit_online_mode(self):
        parser = build_parser()
        self.assertTrue(parser.parse_args([]).offline)
        self.assertTrue(parser.parse_args(["--offline"]).offline)
        self.assertFalse(parser.parse_args(["--online"]).offline)
