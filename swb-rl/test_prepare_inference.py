import hashlib
import tempfile
import unittest
from pathlib import Path

import torch

from prepare_inference import export_checkpoint


class ExportTests(unittest.TestCase):
    def test_export_preserves_weights_versions_and_original(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "release.pt"
            destination = root / "inference" / "policy.pt"
            config = {
                "opponent_external_manifest": r"E:\SWB project\pool.json",
                "opponent_external_weight": 0.8,
                "rollout_workers": 8,
                "policy_architecture": "entity_action_v1",
                "observation_version": "v4.1",
                "hidden_size": 512,
            }
            weights = {"weight": torch.arange(12).reshape(3, 4)}
            versions = {"observation_version": "v4.1", "card_vocabulary_sha256": "abc"}
            torch.save({
                "checkpoint_schema_version": 2,
                "model_state": weights,
                "versions": versions,
                "optimizer_state": {"training_only": True},
                "trainer": {"config": config, "master_seed": 7, "agent_steps": 123},
            }, source)
            before = source.read_bytes()
            record = export_checkpoint(source, destination)
            result = torch.load(destination, weights_only=False)
            self.assertEqual(source.read_bytes(), before)
            self.assertEqual(record["source_sha256"], hashlib.sha256(before).hexdigest())
            self.assertTrue(torch.equal(result["model_state"]["weight"], weights["weight"]))
            self.assertEqual(result["versions"], versions)
            self.assertNotIn("optimizer_state", result)
            actual = result["trainer"]["config"]
            self.assertIsNone(actual["opponent_external_manifest"])
            self.assertEqual(actual["opponent_external_weight"], 0)
            self.assertEqual(actual["rollout_workers"], 1)
            for key in ("hidden_size", "policy_architecture", "observation_version"):
                self.assertEqual(actual[key], config[key])
            self.assertEqual(result["trainer"]["master_seed"], 7)
            self.assertTrue(result["web_inference_provenance"]["inference_only"])

    def test_refuses_to_overwrite_release(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "release.pt"
            source.write_bytes(b"original")
            with self.assertRaises(ValueError):
                export_checkpoint(source, source)
            self.assertEqual(source.read_bytes(), b"original")

    def test_rejects_unknown_checkpoint_schema(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "release.pt"
            torch.save({"checkpoint_schema_version": 999}, source)
            destination = root / "inference.pt"
            with self.assertRaises(ValueError):
                export_checkpoint(source, destination)
            self.assertFalse(destination.exists())


if __name__ == "__main__":
    unittest.main()
