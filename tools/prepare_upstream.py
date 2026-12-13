"""Fetch only the four attributed dependencies at a pinned commit.

No teammate implementation is committed to this individual repository.
Every file is verified against external.lock.json before it is installed.
An existing checkout can be used offline with --source /path/to/checkout.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import shutil
import ssl
import subprocess
from urllib.error import URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def fetch_bytes(url):
    try:
        with urlopen(Request(url, headers={"User-Agent": "AL-Portfolio-Juhee"}), timeout=60) as response:
            return response.read()
    except URLError as error:
        # Python.org macOS installs can lack a configured CA bundle. System curl
        # uses the OS trust store; TLS verification remains enabled in both paths.
        curl = shutil.which("curl")
        if not isinstance(error.reason, ssl.SSLCertVerificationError) or not curl:
            raise
        return subprocess.run([curl, "--fail", "--location", "--silent", "--show-error",
                               "--max-time", "60", url], check=True, capture_output=True).stdout


def prepare(source=None):
    lock = json.loads((ROOT / "external.lock.json").read_text())
    target = ROOT / ".external" / "upstream"
    payloads = {}
    for name, expected in lock["files"].items():
        destination = target / name
        if source is not None:
            data = (source / name).read_bytes()
        elif destination.is_file() and sha256(destination.read_bytes()).hexdigest() == expected:
            data = destination.read_bytes()
        else:
            url = f"https://raw.githubusercontent.com/{lock['repository']}/{lock['commit']}/{name}"
            data = fetch_bytes(url)
        if sha256(data).hexdigest() != expected:
            raise ValueError(f"Dependency checksum mismatch: {name}")
        payloads[name] = data
    for name, data in payloads.items():
        destination = target / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
    print(f"Verified {len(payloads)} external files at {lock['commit']}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    prepare(parser.parse_args().source)
