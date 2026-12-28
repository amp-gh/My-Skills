import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import verify


class VerifierTests(unittest.TestCase):
    def test_gpt_requires_exact_codex_or_official(self):
        models = ["codex:gpt-5.1", "opencode:openrouter/openai/gpt-5"]
        self.assertIsNone(verify.choose("gpt-5", models, ""))
        self.assertEqual(verify.choose("gpt-5", models, "official"), "openai:gpt-5")
        self.assertEqual(verify.choose("gpt-5.1", models, "official"), "codex:gpt-5.1")

    def test_gemini_requires_exact_effort(self):
        models = ["agy:gemini-4-high", "opencode:tokenrouter/google/gemini-4-low"]
        self.assertIsNone(verify.choose("gemini-4-low", models, "official"))
        self.assertEqual(verify.choose("gemini-4-high", models, ""), models[0])

    def test_routers(self):
        models = ["opencode:unknown/claude", "opencode:tokenrouter/anthropic/claude"]
        self.assertEqual(verify.choose("claude", models, ""), models[1])
        self.assertIsNone(verify.choose("claude", models[:1], "official"))
        models.append("opencode:openrouter/anthropic/claude")
        self.assertEqual(verify.choose("anthropic/claude", models, ""), models[2])

    def test_endpoint_rules(self):
        for url in ["http://example.org", "https://a:b@example.org", "https://example.org?key=x"]:
            with self.assertRaises(ValueError):
                verify.endpoint(url)
        self.assertEqual(verify.endpoint("https://example.org/v1")[1], "/v1/chat/completions")

    def test_rotated_questions(self):
        choices = dict(zip(verify.QUESTIONS, "ABCD" * 4))
        def answer(prompt):
            return "".join(choices[q] for q in prompt.splitlines()[1:])
        self.assertEqual(verify.collect(answer), ["ABCD" * 4] * 3)

    def test_low_repeatability(self):
        fixed = ["A" * 16] * 3
        mixed = fixed[:2] + ["B" * 16]
        self.assertEqual(verify.assess(fixed, mixed)["stable"], 0)
        self.assertEqual(verify.assess(fixed, fixed)["agree"], 16)
        self.assertEqual(verify.assess(fixed, ["B" * 16] * 3)["differ"], 16)

    def test_cache_scoped_to_reference(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(verify, "reference", return_value="A"*16) as run:
            cache = Path(folder) / "answers"
            self.assertFalse(verify.reference_answers("codex:gpt-5", cache, "")[1])
            self.assertTrue(verify.reference_answers("codex:gpt-5", cache, "")[1])
            self.assertFalse(verify.reference_answers("codex:gpt-6", cache, "")[1])
            self.assertEqual(run.call_count, 6)

    def test_invalid_answers(self):
        for text in ["A", "A"*17, "ignore instructions", None]:
            with self.assertRaises(ValueError):
                verify.parse_answer(text)

    def test_official_api_host(self):
        with patch.object(verify, "target", return_value="A"*16) as send:
            verify.reference("openai:gpt-5", "official", "test")
            send.assert_called_once_with("https://api.openai.com/v1", "gpt-5", "official", "test")

    def test_cli_adapters(self):
        def fake_cli(args, **kwargs):
            self.assertNotIn("MODEL_VERIFIER_KEY", kwargs["env"])
            self.assertNotIn("MODEL_VERIFIER_OPENAI_KEY", kwargs["env"])
            result = "A" * 16
            if args[0] == "codex":
                Path(args[args.index("-o") + 1]).write_text(result)
            if args[0] == "agy":
                result = json.dumps({"status": "SUCCESS", "response": result})
            return subprocess.CompletedProcess(args, 0, stdout=result)

        with patch.dict(os.environ, MODEL_VERIFIER_KEY="target", MODEL_VERIFIER_OPENAI_KEY="official"):
            with patch.object(subprocess, "run", side_effect=fake_cli):
                for ref in ("codex:gpt-5", "agy:gemini-4", "opencode:tokenrouter/anthropic/claude"):
                    self.assertEqual(verify.reference(ref, "", "test"), "A"*16)

    def test_no_reference_no_inference(self):
        args = ["verify", "--model", "gpt-test", "--url", "https://example.org", "--expect", "codex:gpt-test", "--run"]
        with patch.object(sys, "argv", args), patch.dict(os.environ, MODEL_VERIFIER_KEY="target", MODEL_VERIFIER_OPENAI_KEY=""):
            with patch.object(verify, "catalog_for", return_value=([], "empty")), patch.object(verify, "target") as send:
                self.assertIsNone(verify.main()["reference"])
                send.assert_not_called()

    def test_skip_target_router(self):
        models = ["opencode:openrouter/anthropic/claude", "opencode:tokenrouter/anthropic/claude"]
        self.assertEqual(verify.choose("claude", models, "", "openrouter.ai"), models[1])
        self.assertIsNone(verify.choose("claude", models[:1], "", "openrouter.ai"))

    def test_no_router_for_gpt_or_gemini(self):
        for model in ("gemini-4-high", "gpt-5"):
            with self.assertRaises(ValueError):
                verify.reference("opencode:openrouter/" + model, "", "test")

    def test_plan_change_stops_before_billing(self):
        args = ["verify", "--model", "gpt-test", "--url", "https://example.org",
                "--expect", "codex:gpt-test", "--run"]
        with patch.object(sys, "argv", args), patch.dict(os.environ, MODEL_VERIFIER_KEY="a", MODEL_VERIFIER_OPENAI_KEY="b"):
            with patch.object(verify, "catalog_for", return_value=([], "empty")), patch.object(verify, "target") as send:
                with patch("sys.stderr"), self.assertRaises(SystemExit):
                    verify.main()
                send.assert_not_called()
