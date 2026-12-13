"""Build the app for the current system:
    Windows -> dist/ScriptTranscriber.exe        (a single file)
    macOS   -> dist/Script Transcriber.app       (+ a zip for sharing)
Run: python build.py   (first: pip install -r requirements.txt pyinstaller)"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAME = "ScriptTranscriber"
PRETTY = "Script Transcriber"

args = [
    sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed",
    "--name", NAME,
    "--add-data", "ui:ui",
    "--add-data", "config:config",
    "--add-data", "template:template",
    "--collect-all", "imageio_ffmpeg",
    "--collect-data", "docx",
    "desktop.py",
]
if sys.platform == "win32":
    args[5:5] = ["--onefile", "--icon", "build_assets/icon.ico"]
elif sys.platform == "darwin":
    args[5:5] = ["--icon", "build_assets/icon.icns", "--osx-bundle-identifier", "app.scripttranscriber"]

subprocess.run(args, cwd=ROOT, check=True)

dist = ROOT / "dist"
if sys.platform == "win32":
    exe = dist / f"{NAME}.exe"
    subprocess.run([str(exe), "--selftest"], check=True)
    print("Done:", exe)
elif sys.platform == "darwin":
    app = dist / f"{NAME}.app"
    pretty = dist / f"{PRETTY}.app"
    if pretty.exists():
        shutil.rmtree(pretty)
    app.rename(pretty)
    subprocess.run([str(pretty / "Contents" / "MacOS" / NAME), "--selftest"], check=True)
    zip_path = dist / f"{NAME}-mac.zip"
    subprocess.run(["ditto", "-c", "-k", "--keepParent", str(pretty), str(zip_path)], check=True)
    print("Done:", pretty, "and", zip_path)
else:
    subprocess.run([str(dist / NAME / NAME), "--selftest"], check=True)
    print("Done:", dist / NAME)
