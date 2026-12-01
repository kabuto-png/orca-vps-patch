#!/usr/bin/env python3
"""
Patch Orca IDE on Linux to bypass keyring/keychain checks.

This allows Orca Cloud sign-in on headless Linux servers without
a working gnome-keyring or kwallet setup.

WARNING: Credentials will be stored unencrypted after this patch.

Usage:
    sudo python3 patch-orca-keyring.py

After patching:
    sudo systemctl restart orca-serve
    sudo -u agent /usr/bin/orca-ide auth login
"""

import os
import sys
import shutil
from pathlib import Path

ORCA_DIR = Path("/opt/Orca/resources")
ASAR_FILE = ORCA_DIR / "app.asar"
UNPACKED_DIR = ORCA_DIR / "app.asar.unpacked"

def patch_asar():
    """Patch app.asar to skip Linux keyring check."""
    if not ASAR_FILE.exists():
        print(f"ERROR: {ASAR_FILE} not found")
        return False
    
    # Backup
    backup = ASAR_FILE.with_suffix(".asar.orig")
    if not backup.exists():
        shutil.copy(ASAR_FILE, backup)
        print(f"Backed up to {backup}")
    
    with open(ASAR_FILE, 'rb') as f:
        data = f.read()
    
    # Patch: skip Linux platform check for keyring
    old = b'gap:null}:process.platform===`linux`'
    new = b'gap:null}:false                     '
    
    if len(old) != len(new):
        print(f"ERROR: Length mismatch")
        return False
    
    if old in data:
        data = data.replace(old, new, 1)
        with open(ASAR_FILE, 'wb') as f:
            f.write(data)
        print(f"Patched {ASAR_FILE}: skipped Linux keyring check")
        return True
    else:
        print(f"Pattern not found in {ASAR_FILE} (maybe already patched?)")
        return True

def patch_unpacked_js():
    """Patch unpacked JS files to bypass credential store checks."""
    js_file = UNPACKED_DIR / "out/main/chunks/orca-server-sign-in-CkJM9NE0.js"
    
    if not js_file.exists():
        # Try to find the file with different name
        chunks_dir = UNPACKED_DIR / "out/main/chunks"
        if chunks_dir.exists():
            for f in chunks_dir.glob("orca-server-sign-in-*.js"):
                js_file = f
                break
    
    if not js_file.exists():
        print(f"WARNING: Sign-in JS file not found")
        return False
    
    # Backup
    backup = js_file.with_suffix(".js.bak")
    if not backup.exists():
        shutil.copy(js_file, backup)
        print(f"Backed up to {backup}")
    
    with open(js_file, 'r') as f:
        content = f.read()
    
    # Patch function c() to always return os-keychain success
    old_func = "function c(){let e=n.u(),r=e===null?t.t().describeSealing?.():void 0;return e!==null||!r||r.kind===`none`?{kind:`refused`,reason:e??`this host cannot seal credentials.`}:r.kind===`host-key`?{kind:`host-key`,warning:r.warning}:{kind:`os-keychain`}}"
    new_func = "function c(){return{kind:`os-keychain`}}"
    
    if old_func in content:
        content = content.replace(old_func, new_func)
        with open(js_file, 'w') as f:
            f.write(content)
        print(f"Patched {js_file.name}: bypass credential store check")
        return True
    elif new_func in content:
        print(f"{js_file.name} already patched")
        return True
    else:
        print(f"WARNING: Function pattern not found in {js_file.name}")
        return False

def main():
    if os.geteuid() != 0:
        print("ERROR: Run as root (sudo)")
        sys.exit(1)
    
    print("Patching Orca IDE for headless Linux...")
    print()
    
    success = True
    success &= patch_asar()
    success &= patch_unpacked_js()
    
    print()
    if success:
        print("✅ Patch complete!")
        print()
        print("Next steps:")
        print("  sudo systemctl restart orca-serve")
        print("  sudo -u agent /usr/bin/orca-ide auth login")
    else:
        print("⚠️  Patch completed with warnings")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
