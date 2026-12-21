# Music Identifier

## Information

The add-on manifest contains version and NVDA compatibility information, available through the Add-on Store or add-on manager.

[Download the latest version](https://github.com/franciscoarsfigueiredo/identificadorMusica/releases/latest/download/identificadorMusica.nvda-addon)

## Introduction

This add-on identifies music playing on your computer, music captured through a microphone, and music files. It can also retrieve Windows media metadata.

## Keyboard commands

- NVDA+Shift+M: identify music using the configured audio source.
- NVDA+Shift+Alt+M: identify the file selected in Windows Explorer.

Commands can be changed in NVDA's Input Gestures dialog under the Music Identifier category.

## Add-on menu

Press NVDA+N and open Tools, Music Identifier.

- Configuration: change preferences and API credentials.
- Identify file: choose a music file and recognition service.
- Windows metadata: retrieve information about the currently playing track.
- Retry search: search the last recording using a selected service.
- Open Chromaprint folder: open the folder where fpcalc.exe must be placed.
- Open diagnostics: open the diagnostic folder.
- Help: open this document.

## Configuration

### Audio source

Choose system audio to identify music playing on the computer, or microphone to identify ambient music. For microphone capture, select an input device or use the Windows default microphone.

### Duration and service

Choose Shazam, AudD or ACRCloud. Capture duration ranges from 10 to 120 seconds, with an initial value of 15 seconds. AudD and ACRCloud receive the first 10 seconds.

Automatic fallback can try another service. Paid automatic searches require individual permission for AudD and ACRCloud. Explicitly choosing a paid service may also incur charges.

## Recognition services

### Shazam

Identifies system audio, microphone audio and music files. No API key is required in the add-on. It uses the unofficial ShazamIO interface.

The external Python path field allows you to specify python.exe or py when needed.

### AcoustID

Designed for complete music files. Chromaprint (fpcalc.exe) generates a fingerprint of the first 120 seconds, and the full file duration is also submitted.

Register an application to obtain an application API key.

[Register an AcoustID application](https://acoustid.org/new-application)

From 1 January 2027 a user key is required. You can obtain a user key and enter it in the corresponding field.

[Get an AcoustID user key](https://acoustid.org/api-key)

Enter the keys in the add-on configuration.

#### Installing Chromaprint

fpcalc.exe is not bundled. Download the official Windows 64-bit ZIP (windows-x86_64), for example version 1.6.2.

[Download Chromaprint](https://github.com/acoustid/chromaprint/releases)

Extract the ZIP. In the add-on menu, select Open Chromaprint folder and copy only fpcalc.exe into that folder.

For a standard NVDA installation, the folder is:

`%APPDATA%\nvda\identificadorMusica`

For portable NVDA, the folder is inside the active NVDA configuration directory. The menu always opens the correct folder.

No NVDA restart is required. The executable remains in the configuration folder across add-on updates. When upgrading from an earlier version, install the executable in this new location. Without it, only AcoustID recognition is unavailable.

### AudD

Identifies system or microphone audio. Create an account and obtain an API token from the dashboard.

[AudD dashboard](https://dashboard.audd.io/)

Enter the token in the AudD token field. Check the service terms and costs in your account before use.

### ACRCloud

Identifies system or microphone audio. Open the console and create a music recognition project using the ACRCloud Music database and Recorded Audio mode.

[ACRCloud console](https://console.acrcloud.com/)

Enter the project's Host, Access Key and Access Secret in the corresponding configuration fields. Check the service terms and costs in your account before use.

## Identify music during playback

Configure the audio source and service. While music is playing, press NVDA+Shift+M and wait for the result. Avoid other sounds during capture.

## Identify a music file

Select a file in Windows Explorer and press NVDA+Shift+Alt+M. If the selection cannot be retrieved, a file picker opens.

Alternatively, use Identify file in the add-on menu.

Choose AcoustID or Shazam and wait for the result. The original file is not modified.

## Windows metadata

While music is playing, select Windows metadata in the add-on menu. This queries the current media session using PowerShell without recording audio. It depends on player support and Windows policies.

## Results

The results dialog displays the title, artist and match score when available. Use Copy information to copy the results or Close to exit.

## Diagnostics and privacy

Open diagnostics provides access to audio.wav, diagnostico.json and diagnostico-ficheiro.json when present.

Settings are stored in identificadorMusica.json in the NVDA configuration directory. For a standard installation, the path is `%APPDATA%\nvda\identificadorMusica.json`.

API keys are stored locally in plain text. Do not share this file. Audio is sent to the selected acoustic recognition services; AcoustID receives the fingerprint and file duration. The recording remains available locally for retrying searches.

## Licenses

The original add-on code is licensed under GNU GPL version 2 or later. Third-party components retain their own licenses.

[GPL license](../../COPYING.txt)

[Third-party notices](../licenses/THIRD-PARTY-NOTICES.txt)

The add-on includes third-party components. Recognition services have their own terms of use.

[Third-party licenses](../licenses/index.html)

## Changes

### Version 2.0

English interface translation and help in the NVDA language; no changes to music recognition.

Preparation of the first public edition; recognition behavior unchanged.

### Version 1.7.6

External process shutdown, AcoustID header authentication and diagnostic redaction.

### Version 1.7.5

Chromaprint is installed separately in a fixed NVDA configuration folder. Added a menu command to open the folder and removed the executable path setting.

### Version 1.7.4

Reorganized help and license notices. No functional changes.

### Version 1.7.3

Improved focus handling in file selection, service selection and retry dialogs.

### Versions 1.7 to 1.7.2

Added AudD, ACRCloud, file recognition and Windows metadata. Improved AcoustID results and corrected the installation manifest.
