#!/usr/bin/env python3
"""
Validity 138a:00ab Forensic Dissector
A professional utility for parsing encrypted TLS-over-USB binary streams.
"""
import sys
import struct

def analyze_capture(file_path):
    with open(file_path, "rb") as f:
        data = f.read()

    print(f"{'OFFSET':<12} | {'TYPE':<16} | {'LEN':<8} | {'DESC'}")
    print("="*60)
    
    ptr = 0
    while ptr < len(data) - 5:
        # Search for MAGIC HEADER f0 b0 5e 54 a4
        if data[ptr:ptr+5] == b'\xf0\xb0\x5e\x54\xa4':
            tls_type = data[ptr+5]
            if tls_type in [0x16, 0x17]:
                tls_len = struct.unpack(">H", data[ptr+8:ptr+10])[0]
                desc = "Handshake" if tls_type == 0x16 else "Application Data"
                print(f"0x{ptr:08x}   | {desc:<16} | {tls_len:<8} | Detected TLS Record")
                ptr += (10 + tls_len)
                continue
        ptr += 1

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: ./pcap_analyzer.py <binary_dump>")
    else:
        analyze_capture(sys.argv[1])
