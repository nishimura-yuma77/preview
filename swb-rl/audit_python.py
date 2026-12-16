"""Audit installed Python versions, including the PyTorch CPU wheel.

Run in a disposable runtime container with pip-audit installed. pip-audit's
ordinary installed-package scan skips torch's +cpu version because PyPI lists
the upstream version without the local build suffix. Map that single package
to its exact upstream version rather than silently omitting it from the audit.
This checks published Python advisories, not OS packages or custom-wheel code.
"""

from importlib.metadata import distributions
from pathlib import Path
import subprocess
import tempfile


def main():
    requirements = []
    for distribution in distributions():
        name = distribution.metadata["Name"]
        version = distribution.version
        if name.lower() == "torch" and version.endswith("+cpu"):
            upstream_version = version.removesuffix("+cpu")
            print(f"Auditing torch {version} as PyPI torch=={upstream_version}", flush=True)
            version = upstream_version
        requirements.append(f"{name}=={version}")
    with tempfile.TemporaryDirectory(prefix="swb-audit-") as temporary:
        path = Path(temporary) / "installed.txt"
        path.write_text("\n".join(sorted(requirements)) + "\n")
        subprocess.run([
            "pip-audit", "--disable-pip", "--no-deps", "-r", str(path),
            "--progress-spinner", "off",
        ], check=True)


if __name__ == "__main__":
    main()
