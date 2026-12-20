#!/usr/bin/env python3
"""Create a local Sonatype bundle using an explicitly selected authorized GPG key.

No network, no uploads, no private key export. Run `mvn clean verify` first.
"""
import argparse
import hashlib
import pathlib
import re
import shutil
import subprocess
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
GROUP = "pro/bitpal"
VERSION = "1.0.0"
ARTIFACT = "bitpal-sdk"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fingerprint", required=True, help="Full fingerprint of the chosen primary signing key")
    p.add_argument("--output", type=pathlib.Path, required=True, help="New archive outside source tree")
    args = p.parse_args()
    fingerprint = args.fingerprint.upper()
    if not re.fullmatch(r"[A-F0-9]{40}", fingerprint):
        p.error("Provide an exact 40-hex primary GPG fingerprint")
    output = args.output.resolve()
    if output.exists():
        p.error("Refusing to overwrite an existing archive")
    if ROOT in output.parents and not output.is_relative_to(ROOT / "target"):
        p.error("Choose target/ or an external directory")
    stem = f"{ARTIFACT}-{VERSION}"
    artifacts = {f"{stem}.pom": ROOT / "pom.xml"}
    for suffix in ("", "-sources", "-javadoc"):
        name = f"{stem}{suffix}.jar"
        artifacts[name] = ROOT / "target" / name
    if not all(path.is_file() for path in artifacts.values()):
        p.error("Run mvn clean verify to generate all four artifacts")
    # Verify a real primary key was explicitly selected, not an ambiguous user ID.
    fields = subprocess.check_output(["gpg", "--with-colons", "--list-secret-keys", fingerprint], text=True)
    rows = [r.split(":") for r in fields.splitlines()]
    actual = next((r[9] for r in rows if r[0] == "fpr"), None)
    if actual != fingerprint:
        p.error("Chosen fingerprint must match the primary local signing key")
    with tempfile.TemporaryDirectory(prefix="bitpal-central-bundle-") as temp:
        base = pathlib.Path(temp)
        folder = base / GROUP / ARTIFACT / VERSION
        folder.mkdir(parents=True)
        for name, source in artifacts.items():
            target = folder / name
            shutil.copyfile(source, target)
            signature = target.with_name(name + ".asc")
            subprocess.run(["gpg", "--armor", "--detach-sign", "--local-user", fingerprint, "--output", str(signature), str(target)], check=True)
            subprocess.run(["gpg", "--verify", str(signature), str(target)], check=True)
            data = target.read_bytes()
            for alg in ("md5", "sha1", "sha256", "sha512"):
                target.with_name(name + "." + alg).write_text(hashlib.new(alg, data, usedforsecurity=False).hexdigest()+"\n", encoding="ascii")
        output.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as z:
            for f in sorted(folder.iterdir()):
                z.write(f, f.relative_to(base).as_posix())
    print(f"Signed bundle created: {output}")

if __name__ == "__main__":
    main()
