#!/usr/bin/env python3
"""Patch the UniXNU core for the pixel-style Android boot-flag menu actions
(mccding/Snapdragon8Elite-Hackintosh 0003 patch) and add the HyperOS entry to
the generated unixnu.toml payload config."""
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path.cwd()
CORE = ROOT / 'UniXNU'
PATCH_URL = (
    'https://raw.githubusercontent.com/mccding/Snapdragon8Elite-Hackintosh/'
    'main/firmware/patches/unixnu/0003-UniXNULib-piano-boot-flag-menu-actions.patch'
)
patch = Path('/tmp/piano0003.patch')
if not patch.exists():
    patch.write_bytes(urllib.request.urlopen(PATCH_URL, timeout=60).read())

inf = CORE / 'package/UniXNUPkg/Library/UniXNULib/UniXNULib.inf'
s = inf.read_text()
if 'PianoBootFlag.c' not in s:
    marker = '  Volume.c\n'
    if marker not in s:
        sys.exit('UniXNULib.inf: Volume.c marker missing')
    s = s.replace(marker, marker + '  PianoBootFlag.h\n  PianoBootFlag.c\n', 1)
    inf.write_text(s)

payload = CORE / 'scripts/unixnu/payload.py'
t = payload.read_text()
marker = '    # A loaded configuration replaces the built-in menu'
entry = (
    "    config += ('[[entry]]\\nid = \"android\"\\ntitle = \"HyperOS\"\\n"
    "type = \"action\"\\naction = \"android\"\\n')\n"
)
if 'id = "android"' not in t:
    if marker not in t:
        sys.exit('payload.py: menu marker missing')
    t = t.replace(marker, entry + marker, 1)
    payload.write_text(t)

subprocess.run(
    ['git', '-C', str(CORE), 'apply',
     '--exclude=package/UniXNUPkg/Library/UniXNULib/UniXNULib.inf', str(patch)],
    check=True,
)
subprocess.run(['git', '-C', str(CORE), 'diff', '--stat'], check=True)
print('core patched for android/android-default/macos-default menu actions')
