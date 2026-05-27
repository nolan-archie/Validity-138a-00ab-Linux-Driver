# Validity 138a:00ab USB / TLS Protocol Specification

This document details the reverse-engineered wire protocol, logical framing, and cryptographic processes of the Synaptics/Validity `138a:00ab` fingerprint sensor.

---

## 1. Transport Layer Framing

The USB communication happens primarily across Bulk Transfer endpoints. Every transaction is wrapped in a custom transport header before the TLS layer payload begins.

### Magic Packet Header
Most data packets are framed with a signature 5-byte magic header indicating a logical command block:
`f0 b0 5e 54 a4`

A typical read or write transaction is structured as follows:
```
+--------------------+---------------------+-----------------------------+
| USB Bulk Header    | Device Magic Header | TLS Record Layer            |
| (Endpoints)        | f0 b0 5e 54 a4 ...  | (16 03 03 ... / 17 03 03)   |
+--------------------+---------------------+-----------------------------+
```

---

## 2. Cryptographic Architecture (TLS-over-USB)

Biometric data security is enforced by running a standard TLS 1.2 server directly within the sensor firmware. 

### Record Types
When analyzing raw streams, packets can be filtered by their TLS Content Type:
* `16 03 03` — Handshake Record (ClientHello, ServerHello, Key Exchange)
* `17 03 03` — Encrypted Application Data (Actual fingerprint templates and scan lines)

### Session Negotiation (ServerHello)
The device acts as the **TLS Server**. The host driver acts as the **TLS Client**. During our packet analysis, the `ServerHello` handshake record (identifiable by the `02` byte at offset `i+5` inside handshake records) was observed exactly three times matching the device's three hardware startup phases:
1. **Initial Power On / Enumeration**: Pre-boot stage.
2. **Intermediate Mode**: Firmware loading and internal self-test.
3. **Application Mode**: Secure session active and ready for scanning commands.

### Active Cipher Suite
The ServerHello record advertises Cipher Suite `0x003d`:
* **Symmetric Encryption**: AES-256 in CBC mode.
* **Key Exchange**: RSA.
* **Integrity**: SHA-256 HMAC.

---

## 3. Pre-Shared Key (PSK) Derivation

The secure channel relies on an implementation-specific Pre-Shared Key (PSK) derived from host variables to prevent generic MitM attacks. The host driver computes the symmetric keys using the system product name and system serial number.

### Derivation Pipeline
The keys are generated using a Pseudo-Random Function (PRF) based on HMAC-SHA256:

$$\text{Seed} = \text{Product Name} \parallel \text{0x00} \parallel \text{Serial Number} \parallel \text{0x00}$$
$$\text{PSK}_{\text{Encryption}} = \text{PRF}(\text{Password}_{\text{Hardcoded}}, \text{"GWK"} \parallel \text{Seed}, 32)$$
$$\text{PSK}_{\text{Validation}} = \text{PRF}(\text{PSK}_{\text{Encryption}}, \text{"GWK\_SIGN"} \parallel \text{Signature}_{\text{Hardcoded}}, 32)$$

These computed Pre-Shared Keys act as the anchoring trust element. Without feeding the correct, hardware-bound PSK to the driver during startup, the TLS handshake will fail with a decryption alert, and the USB interface will time out on bulk read commands.
