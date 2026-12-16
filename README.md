# Identificador de Música / Music Identifier 2.0

Francisco Figueiredo and Francisco José Piedade. GPL-2.0-or-later for original code.

Release candidate: public redistribution clearance is pending. See addon/doc/licenses/THIRD-PARTY-NOTICES.txt.

This archive excludes the prebuilt Shazam worker and fpcalc. The add-on supports an external Python interpreter for Shazam. Install Python 3.12 and ShazamIO 0.9.0 in a dedicated environment, then set the interpreter path in the add-on. See addon/doc/pt_PT/readme.md or addon/doc/en/readme.md.

To package the source-only add-on, run `python build.py`. This does not rebuild the bundled worker. The original worker build environment and complete native dependency provenance have not been verified.

## Build the bundled worker (Windows x64)

Use Python 3.12 x64. From the repository root, run these commands in Command Prompt:

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-shazam.txt pyinstaller==6.22.3 pyinstaller-hooks-contrib==2026.11
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onedir --name shazam-worker --collect-all shazamio --collect-all shazamio_core addon\globalPlugins\identificadorMusica\shazam_worker.py
xcopy /E /I /Y dist\shazam-worker addon\globalPlugins\identificadorMusica\shazam-worker
.venv\Scripts\python.exe build.py --bundled
```

These are proposed reconstruction commands, not a verified reproduction of the original build. Test the worker against a local audio file and test the resulting add-on in NVDA. Review the licenses and native dependencies of any newly built worker before distributing it. The original binary inventory is in addon/doc/licenses/WORKER-SHA256.txt. Do not commit credentials or diagnostic logs.
