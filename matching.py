"""Compares roles to my resume with an AI model that runs on my own computer"""

import json
import urllib.request
from pathlib import Path

# git ignores this file so my resume never ends up on GitHub
RESUME_PATH = Path(__file__).with_name("resume.txt")

# localhost means this computer, so my resume never gets sent anywhere
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3.5:9b"

# loading the model can take over a minute the first time
TIMEOUT_SECONDS = 300

# Ollama only reads 4096 tokens by default and quietly cuts off the rest
CONTEXT_TOKENS = 8192

# answers are normally way shorter than this, it's here in case the model gets stuck repeating
MAX_ANSWER_TOKENS = 1500

INSTRUCTIONS = """
You compare a student's resume to an internship and decide how well they fit.
Only use facts from the resume, and never assume a skill that isn't in it.

Go through the job's qualifications one at a time, up to 10 of them:
- Keep each name under 10 words, and skip soft skills like communication and teamwork.
- required is false if the job calls it preferred, a plus, a bonus or nice to have.
- met is true if the resume shows it. When the job gives options or examples, like "such as"
  or "or", one of them is enough.

Then score the fit from 1 to 5:
5 = meets every requirement and has related projects or experience
4 = meets most requirements
3 = meets about half of them
2 = misses most of them
1 = can't apply, for example it needs a PhD or a different graduation year
"""

# the model has to answer in this shape, and the score is last so it comes after the reasoning
ANSWER_FORMAT = {
    "type": "object",
    "properties": {
        "qualifications": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "required": {"type": "boolean"},
                    "met": {"type": "boolean"},
                },
                "required": ["name", "required", "met"],
            },
        },
        "reason": {"type": "string", "description": "One or two short sentences"},
        "score": {"type": "integer", "enum": [1, 2, 3, 4, 5]},
    },
    "required": ["qualifications", "reason", "score"],
}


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


def ask_model(prompt: str) -> str:
    """Send one prompt to Ollama and return the model's answer"""
    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": INSTRUCTIONS},
            {"role": "user", "content": prompt},
        ],
        "format": ANSWER_FORMAT,
        "stream": False,
        # thinking first took over a minute and a half per job, without it it's closer to 15 seconds
        "think": False,
        # temperature 0 keeps the scores about the same every time
        "options": {
            "temperature": 0,
            "num_ctx": CONTEXT_TOKENS,
            "num_predict": MAX_ANSWER_TOKENS,
        },
    }
    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return json.load(response)["message"]["content"]


def score_role(resume: str, title: str, description: str) -> dict:
    """Get a score from 1 to 5, the reason for it and which qualifications I meet"""
    prompt = f"RESUME\n{resume}\n\nINTERNSHIP\n{title}\n{description}"
    return json.loads(ask_model(prompt))


def missing_requirements(answer: dict) -> list[str]:
    # skipping the optional ones here works better than asking the model to leave them out
    return [
        item["name"] for item in answer["qualifications"]
        if item["required"] and not item["met"]
    ]
