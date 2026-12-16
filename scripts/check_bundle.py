"""Prevent accidental installation of local ML dependencies into Vercel functions."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
BLOCKED = {
    "torch", "tensorflow", "sentence-transformers", "transformers",
    "langchain", "langchain-community", "langchain-huggingface",
    "langgraph", "faiss-cpu", "numpy", "scipy", "matplotlib",
    "scikit-learn", "pytest", "jupyter",
}
MAX_INSTALL_BYTES = 300 * 1024 * 1024


def check_requirements():
    lines = (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
    packages = []
    for line in lines:
        requirement = line.split("#", 1)[0].strip()
        if not requirement:
            continue
        assert not requirement.startswith(("-r", "--", ".")), (
            f"Unexpected production requirement directive: {requirement}"
        )
        match = re.match(r"^([A-Za-z0-9_.-]+)", requirement)
        assert match, f"Invalid requirement: {requirement}"
        name = match.group(1).lower().replace("_", "-")
        assert name not in BLOCKED, f"{name} belongs in requirements-agent.txt, not Vercel"
        packages.append(name)
    assert "flask" in packages
    print("Serverless packages: " + ", ".join(packages))


def check_size(directory: Path):
    size = sum(f.stat().st_size for f in directory.rglob("*") if f.is_file())
    print(f"Uncompressed installed Python dependencies: {size/1024**2:.1f} MiB")
    assert size < MAX_INSTALL_BYTES, "Runtime dependencies exceed 300 MiB budget"


if __name__ == "__main__":
    check_requirements()
    if len(sys.argv) > 1:
        check_size(Path(sys.argv[1]))
