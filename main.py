"""The Monday Morning Commit Message — one sentence, git commit voice.

Writes the commit-message line to /output/entry.txt (or
$MAKEFUN_OUTPUT_DIR/entry.txt when set) as exact bytes, with no trailing
newline. The line is validated against the competition gate before it is
written (1-200 chars, one line, one sentence, commit-message voice), and
the bytes are read back and verified so a bad write fails loudly.
Standard library only, deterministic: the same line every run.
"""

import hashlib
import os
from pathlib import Path

TEXT = (
    "fix: prod broke Monday because the 9am health check decided the "
    "weekend's silence meant it was dead and restarted it until it "
    "actually was."
)

MIN_CHARS = 1
MAX_CHARS = 200


def validate_entry(text: str) -> None:
    """Check the line against the competition gate and brief."""
    # UTF-8 validity: the exact bytes must round-trip through UTF-8.
    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError:
        raise SystemExit("gate failed: text is not valid UTF-8")
    if encoded.decode("utf-8") != text:
        raise SystemExit("gate failed: UTF-8 round-trip mismatch")
    # No control characters other than the ones a single line may never have.
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise SystemExit("gate failed: control character present")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS) or not text.strip():
        raise SystemExit("gate failed: length out of range")
    if text != text.strip() or "\n" in text or "\r" in text:
        raise SystemExit("gate failed: must be one line, no edge whitespace")
    if not text.startswith("fix: "):
        raise SystemExit("gate failed: must read as a commit message")
    if text.count(".") != 1 or not text.endswith("."):
        raise SystemExit("gate failed: must be exactly one sentence")


def main() -> None:
    validate_entry(TEXT)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out = Path(out_dir) / "entry.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    data = TEXT.encode("utf-8")
    expected_sha = hashlib.sha256(data).hexdigest()
    out.write_bytes(data)
    back = out.read_bytes()
    if back != data:
        raise SystemExit("content mismatch on read-back")
    if hashlib.sha256(back).hexdigest() != expected_sha:
        raise SystemExit("sha256 mismatch on read-back")
    if back.decode("utf-8") != TEXT:
        raise SystemExit("decoded read-back differs from expected text")
    print("wrote %d chars, sha256 %s" % (len(TEXT), expected_sha))


if __name__ == "__main__":
    main()
