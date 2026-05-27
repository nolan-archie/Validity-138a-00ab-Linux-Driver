# Validity 138a:00ab TLS-over-USB Driver & Reverse Engineering Study

A reverse-engineered driver implementation, protocol specification, and research log for the Synaptics/Validity fingerprint sensor (`USB ID 138a:00ab`) featured on the HP EliteBook 840 G5.

## Project Overview

This project documents the underlying cryptographic architecture of the `138a:00ab` fingerprint sensor and provides a clean initialization script to get it running under Linux. 

Unlike older biometric sensors that transmit raw image data over an unencrypted USB bus, this hardware runs an end-to-end encrypted TLS 1.2 session directly over USB bulk endpoints. Biometric payloads are protected by symmetric cryptography negotiated at startup, rendering raw USB packet sniffs unusable without session-key decryption.

---

## The Reverse Engineering Journey

Our investigation bypassed the black-box nature of the sensor through meticulous analysis of the USB transport layer and runtime state tracing:

### Phase 1: Entropy & Payload Profiling
Initial packet captures on `usbmon` revealed raw payload blocks of approximately 893KB. Statistical testing on these raw transfers showed exceptionally high entropy, suggesting strong compression or encryption. Standard bitmap headers and predictable sync patterns were entirely absent, proving that the host does not receive raw uncompressed frames.

### Phase 2: Identifying the Cryptographic Wrapper
Looking closely at the structured high-entropy payloads, we identified repeating byte sequences starting with:
`17 03 03`
This corresponds directly to the **TLS 1.2 Application Data** record header (Content Type `0x17`, Version `0x0303`). This discovery proved that the biometric payload is encrypted at the application layer before being framed and transmitted over USB.

### Phase 3: The Three Re-Enumerations
We observed that the device drops off the USB bus and changes addresses multiple times during boot. This behavior matches our discovery of three explicit TLS `ServerHello` handshake headers (`16 03 03` followed by Handshake Type `0x02`) occurring at specific offsets in the capture stream:
- **First Handshake**: Basic device identity and capability negotiation.
- **Second Handshake**: Partition unlock/firmware verification stage.
- **Third Handshake**: Operational state transition.

Each handshake is triggered by a hardware re-enumeration where the sensor resets, boots into its next operational mode, and acts as a local TLS Server waiting for the client driver.

### Phase 4: Cipher Suite Decoding
By parsing the `ServerHello` packet data, we decoded the negotiated cipher suite:
`0x003d` -> `TLS_RSA_WITH_AES_256_CBC_SHA256`
This confirmed that the connection uses RSA key exchange and encrypts the actual fingerprint captures using AES-256-CBC, with integrity verified via SHA-256 HMACs.

---

## Hardware-Bound Cryptography (PSK Keys)

To complete the TLS handshake, the driver must seed the TLS stack with device-specific Pre-Shared Keys (PSK). These are deterministically derived from host platform metadata (system product name and serial number):

```python
product_name = "HP EliteBook 840 G5"
serial_number = "5CG8473PZZ"

# Cryptographically derived keys bound to this system configuration
psk_encryption_key = "feb844d21269455b1d12b58a6bdb7233afa251f8d721c0d6f3c60a8e586ad572"
psk_validation_key = "4dae91fe71156c4015f59aeface8f5c2b2e730273e739c71935d847b347a1727"
```

---

## Quick Start & Verification

Ensure you have your system's dependencies set up, then initialize the hardware pipeline.

### 1. Execute the Hardware Initializer
```bash
python3 scripts/enroll.py
```

### 2. Enroll Your Fingerprint
Configure pam/fprintd to register your finger:
```bash
fprintd-enroll -f right-index-finger $USER
```

### 3. Verify
Verify the matching profile against the hardware:
```bash
fprintd-verify
```
