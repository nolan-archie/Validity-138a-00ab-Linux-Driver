# Validity 138a:00ab Forensic Protocol Analysis

## 1. Protocol Architecture: TLS over USB (ToU)
The 138a:00ab sensor implements a non-standard TLS 1.2 encapsulation layer over USB bulk transfer endpoints. 

### 1.1 Wire-Protocol Frame Definition
Every command frame is prepended with a 5-byte Magic Header ($M_H$) to signal the logical command gateway.

$$F_n = M_H \parallel \text{TLS}_{\text{RecordLayer}} \parallel \text{Payload}$$

Where:
* $M_H = \text{0xf0b05e54a4}$
* $\text{TLS}_{\text{RecordLayer}} \in \{ \text{0x16, 0x17} \}$

## 2. Cryptographic Anchor: PSK Derivation
The sensor trust-anchor is derived from the host SMBIOS product and serial strings.

### 2.1 Derivation Constant
$$\text{K}_{seed} = \text{Product} \oplus \text{Serial} \parallel \text{0x00}$$
$$\text{PSK} = \text{HMAC-SHA256}(\text{K}_{firmware}, \text{K}_{seed})$$

## 3. Implementation State Machine
1. **Enumeration Mode**: `TLS_Handshake` (Init)
2. **Firmware Integrity Mode**: `TLS_Handshake` (Verify)
3. **Operational Mode**: `TLS_App_Data` (Encrypted stream)
