# Orca VPS Patch

Patch Orca IDE on headless Linux servers to bypass keyring/keychain checks,
allowing Orca Cloud sign-in without gnome-keyring or kwallet.

## Problem

Orca 1.4.x on headless Linux refuses to sign in to Orca Cloud with error:
```
Orca can't save your sign-in on this server: Orca could not tell which 
keyring service this desktop uses, so secrets are stored unencrypted...
```

The `--password-store` flag mentioned in the error doesn't exist in this version.

## Solution

This patch:
1. Skips the Linux platform keyring check in `app.asar`
2. Bypasses the credential store check in unpacked JS files

## Usage

```bash
# On VPS as root
sudo python3 patch-orca-keyring.py

# Restart Orca
sudo systemctl restart orca-serve

# Sign in
sudo -u agent /usr/bin/orca-ide auth login
```

## Warning

⚠️ **Credentials will be stored unencrypted after this patch.**

This patch must be reapplied after each Orca update.

## Tested On

- Ubuntu 24.04 LTS
- Orca IDE 1.4.284

## License

MIT
