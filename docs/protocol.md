# ====================== README.md ======================
# Validity 138a:00ab Linux Driver

Reverse engineered Linux driver for the Validity/Synaptics fingerprint sensor (USB ID 138a:00ab) on HP EliteBook 840 G5.

## Status
**Working** — Fingerprint enrollment and verification confirmed.

## Key Discoveries
- Sensor uses full **TLS 1.2** (RSA key exchange + AES-256-CBC) over USB
- New TLS session created on every re-enumeration
- Frame magic header: `f0 b0 5e 54 a4`
- PSK keys derived from laptop model + serial number

## Derived PSK Keys
```python
product_name = "HP EliteBook 840 G5"
serial_number = "5CG8473PZZ"

psk_encryption_key = "feb844d21269455b1d12b58a6bdb7233afa251f8d721c0d6f3c60a8e586ad572"
psk_validation_key = "4dae91fe71156c4015f59aeface8f5c2b2e730273e739c71935d847b347a1727"
Quick Start
Bashpython3 scripts/enroll.py
fprintd-enroll -f right-index-finger \$USER
fprintd-verify
See docs/protocol.md for detailed analysis.
EOF
====================== protocol.md ======================
cat > docs/protocol.md << 'EOF2'
Validity 138a:00ab Protocol Analysis
TLS over USB

Application Data: 17 03 03
Handshake: 16 03 03
Cipher suite: TLS_RSA_WITH_AES_256_CBC_SHA256
Sensor acts as TLS Server

Frame Structure
Most frames begin with magic: f0 b0 5e 54 a4
PSK Derivation
Derived from laptop product name + serial number using hardcoded constants.
Project Status
Fully functional driver achieved through direct USB traffic analysis and TLS reverse engineering.
