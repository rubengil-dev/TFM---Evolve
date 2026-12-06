"""Where a saved model comes from.

- Fingerprint of the data it was trained on.
- Git commit of the code that trained it.
- Python and library versions it was saved with.
"""

# Imports
import hashlib
import re
import subprocess
from importlib.metadata import PackageNotFoundError, requires, version
from platform import python_version_tuple

import pandas as pd

from bioage.config.paths import ROOT, TRAINED_MODELS


def data_fingerprint(data: pd.DataFrame) -> str:
    """Hash of the rows and columns of data: same data → same fingerprint.

    Args:
        data: Table to identify.

    Returns:
        SHA-256 hash, in hexadecimal.
    """
    rows = pd.util.hash_pandas_object(data, index=False).to_numpy().tobytes()
    columns = ",".join(data.columns).encode()
    return hashlib.sha256(columns + rows).hexdigest()


def code_version() -> str:
    """Git commit of the code, with '-dirty' if src/ has uncommitted changes (the saved models do not count).

    Returns:
        Short commit hash, with the mark if it applies.
    """
    commit = git("rev-parse", "--short", "HEAD")
    changed = git("status", "--porcelain", "--", "src", f":(exclude){TRAINED_MODELS.relative_to(ROOT).as_posix()}")
    return commit + ("-dirty" if changed else "")


def library_versions() -> dict[str, str]:
    """Python (major.minor) and the installed version of each project dependency.

    - Project dependencies = what a saved model needs to predict (pyproject.toml)

    Returns:
        Name → version.
    """
    libraries = [re.split(r"[ ;<>=!~\[]", requirement)[0] for requirement in requires("bioage-es")]
    return {name: installed_version(name) for name in ["python", *libraries]}


def installed_version(name: str) -> str | None:
    """Installed version of a library, or of Python (major.minor).

    - Does not need the project installed: Vercel runs it from its folder

    Args:
        name: Library, or "python".

    Returns:
        Version, or None if it is not installed.
    """
    if name == "python":
        return ".".join(python_version_tuple()[:2])
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def git(*arguments: str) -> str:
    """Output of a git command run at the project root.

    Args:
        *arguments: Git subcommand and its options.

    Returns:
        Standard output, without surrounding whitespace.
    """
    return subprocess.run(["git", *arguments], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
