"""Check the tagged Windows build before it can reach GitHub Releases."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import time

import app_launcher
import app_updater
from make_update_package import source_version


def check_version(tag):
    version = source_version()
    app_updater.version_tuple(version)
    if version != app_launcher.APP_VERSION or (tag and tag not in (version, "v" + version)):
        raise ValueError(f"Release tag {tag!r}, GUI {version} and launcher {app_launcher.APP_VERSION} must match")
    return version


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(app_updater.BLOCK_SIZE), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_files(directory, version):
    exe = directory / f"PaddleOCR_PDF_to_MD_{version}.exe"
    archive = directory / f"PaddleOCR_Update_{version}.zip"
    fixed = app_updater.windows_file_version(exe)
    if not fixed or app_updater.version_tuple(fixed) != app_updater.version_tuple(version):
        raise ValueError(f"Unexpected Windows file version {fixed!r}, expected {version}")
    digest = sha256(exe)
    checksum = directory / (exe.name + ".sha256.txt")
    if checksum.read_text(encoding="ascii").split() != [digest, exe.name]:
        raise ValueError("EXE checksum does not match the release file")
    if archive.stat().st_size > app_updater.MAX_PAYLOAD:
        raise ValueError("Update ZIP exceeds the client download limit")
    with tempfile.TemporaryDirectory() as cache:
        package = app_updater.import_package(archive, "0.0.0.0", cache=cache)
        if (not isinstance(package, app_updater.UpdatePackage) or package.version != version
                or package.filename != exe.name or package.sha256 != digest):
            raise ValueError("Update ZIP does not contain the published EXE")
    # Use LF for the Linux publish job even when the build wrote a Windows CRLF.
    checksum.write_bytes(f"{digest}  {exe.name}\n".encode("ascii"))
    (directory / (archive.name + ".sha256.txt")).write_bytes(f"{sha256(archive)}  {archive.name}\n".encode("ascii"))
    return exe


def verify_startup(exe, version):
    # Use the same readiness handshake as the installer in a fresh profile.
    with tempfile.TemporaryDirectory() as local:
        marker = Path(local) / "PaddleOCR/updates/update-ci/ready"
        marker.parent.mkdir(parents=True)
        env = dict(os.environ, LOCALAPPDATA=local, APPDATA=local, PADDLEOCR_UPDATE_HEALTH=str(marker))
        process = subprocess.Popen([str(exe.resolve())], env=env, cwd=local)
        try:
            deadline = time.monotonic() + 120
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise RuntimeError(f"Windows EXE exited during startup with {process.returncode}")
                if marker.is_file() and marker.read_text(encoding="utf-8").strip() == version:
                    return
                time.sleep(.25)
            raise TimeoutError(f"The packaged GUI did not acknowledge version {version}")
        finally:
            if process.poll() is None:
                subprocess.run(["taskkill.exe", "/PID", str(process.pid), "/T", "/F"], check=True)
                process.wait(timeout=15)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-version", action="store_true")
    args = parser.parse_args()
    version = check_version(os.environ.get("RELEASE_TAG", ""))
    print(f"Verified source version {version}")
    if not args.check_version:
        exe = verify_files(Path("PaddleOCR_PDF_to_MD_EXE"), version)
        verify_startup(exe, version)
        print(f"Verified Windows build {version}")


if __name__ == "__main__":
    main()
