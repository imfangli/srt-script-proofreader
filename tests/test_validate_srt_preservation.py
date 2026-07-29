from __future__ import annotations

import codecs
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = REPOSITORY_ROOT / "skill" / "scripts" / "validate_srt_preservation.py"
SPEC = importlib.util.spec_from_file_location("srt_validator", VALIDATOR)
assert SPEC and SPEC.loader
VALIDATOR_MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = VALIDATOR_MODULE
SPEC.loader.exec_module(VALIDATOR_MODULE)


def srt(*texts: str, second_timestamp: str = "00:00:02,100") -> str:
    blocks = []
    for index, text in enumerate(texts, start=1):
        start = "00:00:00,000" if index == 1 else second_timestamp
        end = "00:00:02,000" if index == 1 else "00:00:04,000"
        blocks.append(f"{index}\n{start} --> {end}\n{text}")
    return "\n\n".join(blocks) + "\n"


class TerminalPunctuationTests(unittest.TestCase):
    def test_detects_unicode_punctuation(self) -> None:
        self.assertTrue(
            VALIDATOR_MODULE.ends_with_forbidden_punctuation("这句话结束……”")
        )
        self.assertTrue(VALIDATOR_MODULE.ends_with_forbidden_punctuation("下一句—"))
        self.assertTrue(VALIDATOR_MODULE.ends_with_forbidden_punctuation("路径/"))

    def test_allows_internal_punctuation_and_retained_closing_mark(self) -> None:
        self.assertFalse(VALIDATOR_MODULE.ends_with_forbidden_punctuation("你好，世界"))
        self.assertFalse(VALIDATOR_MODULE.ends_with_forbidden_punctuation("“你好”"))
        self.assertFalse(VALIDATOR_MODULE.ends_with_forbidden_punctuation("版本 2.0"))

    def test_checks_extra_corrected_cues_too(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.srt"
            corrected = root / "corrected.srt"
            source.write_text(srt("第一句"), encoding="utf-8")
            corrected.write_text(srt("第一句", "额外一句。"), encoding="utf-8")
            errors = VALIDATOR_MODULE.validate(
                VALIDATOR_MODULE.parse_srt(source),
                VALIDATOR_MODULE.parse_srt(corrected),
            )
            self.assertTrue(any("cue count changed" in error for error in errors))
            self.assertTrue(any("cue 2" in error for error in errors))


class CommandLineTests(unittest.TestCase):
    def run_validator(self, source_text: bytes, corrected_text: bytes):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.srt"
            corrected = root / "corrected.srt"
            source.write_bytes(source_text)
            corrected.write_bytes(corrected_text)
            return subprocess.run(
                [sys.executable, str(VALIDATOR), str(source), str(corrected)],
                check=False,
                capture_output=True,
                text=True,
            )

    def test_valid_correction_passes(self) -> None:
        result = self.run_validator(
            srt("今天聊 OPEN AI", "这个模形很好").encode(),
            srt("今天聊 OpenAI", "这个模型很好").encode(),
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_timestamp_change_fails(self) -> None:
        result = self.run_validator(
            srt("第一句", "第二句").encode(),
            srt("第一句", "第二句", second_timestamp="00:00:02,200").encode(),
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("timestamp changed", result.stderr)

    def test_timestamp_whitespace_change_fails(self) -> None:
        source = srt("第一句").encode()
        corrected = (
            srt("第一句")
            .replace(
                "00:00:00,000 --> 00:00:02,000",
                "00:00:00,000 --> 00:00:02,000 ",
            )
            .encode()
        )
        result = self.run_validator(source, corrected)
        self.assertEqual(result.returncode, 1)
        self.assertIn("timestamp changed", result.stderr)

    def test_terminal_punctuation_fails(self) -> None:
        result = self.run_validator(
            srt("第一句").encode(),
            srt("第一句。").encode(),
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("forbidden punctuation", result.stderr)

    def test_missing_source_bom_fails(self) -> None:
        result = self.run_validator(
            codecs.BOM_UTF8 + srt("第一句").encode(),
            srt("第一句").encode(),
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("UTF-8 BOM", result.stderr)


if __name__ == "__main__":
    unittest.main()
