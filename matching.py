"""Compares roles to my resume, everything here stays on my computer"""

from pathlib import Path

# git ignores this file so my resume never ends up on GitHub
RESUME_PATH = Path(__file__).with_name("resume.txt")


def read_resume(path: Path) -> str:
    """Load my resume, or explain what's wrong if there's nothing to load"""
    try:
        # utf-8-sig also handles the hidden marker Notepad sometimes adds at the start
        resume = path.read_text(encoding="utf-8-sig").strip()
    except FileNotFoundError:
        raise ValueError(f"No resume found, save yours as plain text at {path}") from None
    # a blank resume would still get scores from the AI, they just wouldn't mean anything
    if not resume:
        raise ValueError(f"The resume at {path} is empty")
    return resume
