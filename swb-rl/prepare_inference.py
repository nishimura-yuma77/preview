"""Export published league policies for the single-user match simulator.

The upstream simulator constructs a PPOTrainer even for inference. Published
league configs contain Windows paths to training-only opponent manifests.
Create separate, clearly marked inference files without those dependencies;
keep every policy tensor and experiment-version field unchanged.
Original release checkpoints are never modified. These exports cannot resume
training because they deliberately omit optimizer and trajectory state.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import torch


def export_checkpoint(source: Path, destination: Path) -> dict[str, object]:
    if source.resolve() == destination.resolve():
        raise ValueError("source and destination must be different")
    payload = torch.load(source, map_location="cpu", weights_only=False)
    if payload.get("checkpoint_schema_version") != 2:
        raise ValueError("expected a published schema-v2 checkpoint")
    config = dict(payload["trainer"]["config"])
    config.update(
        opponent_external_manifest=None,
        opponent_external_weight=0.0,
        opponent_current_weight=1.0,
        opponent_random_weight=0.0,
        opponent_fixed_weight=0.0,
        opponent_historical_weight=0.0,
        opponent_batching_mode="sequential",
        rollout_workers=1,
    )
    with source.open("rb") as stream:
        source_sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
    provenance = {
        "inference_only": True,
        "source": source.as_posix(),
        "source_sha256": source_sha256,
        "agent_steps": payload["trainer"].get("agent_steps"),
    }
    exported = {
        "checkpoint_schema_version": payload["checkpoint_schema_version"],
        "model_state": payload["model_state"],
        "versions": payload["versions"],
        "trainer": {
            "config": config,
            "master_seed": payload["trainer"]["master_seed"],
        },
        "web_inference_provenance": provenance,
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(".pt.tmp")
    try:
        torch.save(exported, temporary)
        restored = torch.load(temporary, map_location="cpu", weights_only=False)
        if restored["versions"] != payload["versions"]:
            raise ValueError("export changed experiment versions")
        if restored["model_state"].keys() != payload["model_state"].keys():
            raise ValueError("export changed policy parameter names")
        for name, tensor in payload["model_state"].items():
            if not torch.equal(tensor, restored["model_state"][name]):
                raise ValueError(f"export changed policy tensor: {name}")
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
    return {"destination": destination.as_posix(), **provenance}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("/app"))
    args = parser.parse_args()
    checkpoints = args.root / "data" / "checkpoints"
    source_directory = checkpoints / "ppo_evolving_league" / "generation_001"
    sources = sorted(source_directory.glob("seed_*/final.pt"))
    if not sources:
        raise FileNotFoundError(f"no published league checkpoints in {source_directory}")
    records = [
        export_checkpoint(
            source,
            checkpoints / "web_inference" / f"{source.parent.name}.pt",
        )
        for source in sources
    ]
    print(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
