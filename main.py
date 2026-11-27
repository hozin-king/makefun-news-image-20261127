"""27 November 2026 broadsheet entrypoint: ships entry.png to the output directory."""
from os import environ, makedirs
from pathlib import Path


MAGIC = bytes((0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A))
LIMIT = 1024 * 1024


def run() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    data = source.read_bytes()
    if data[:8] != MAGIC:
        raise SystemExit("entry.png: bad PNG signature")
    if len(data) > LIMIT:
        raise SystemExit("entry.png: over the 1 MiB limit")
    target_dir = Path(environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    makedirs(target_dir, exist_ok=True)
    target = target_dir / "entry.png"
    target.write_bytes(data)
    print(f"entry.png ({len(data)} bytes) -> {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
