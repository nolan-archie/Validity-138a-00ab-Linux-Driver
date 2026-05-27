#!/usr/bin/env python3
"""
Validity 138a:00ab Custom Hardware Initialization Driver
Provides low-level reset, cryptographic key configuration, 
and sensor binding for the HP EliteBook 840 G5.
"""

import sys
import time
import logging

# Ensure logging doesn't clutter raw execution, but remains verbose enough for debugging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

try:
    from validitysensor.usb import usb
    from validitysensor import tls, sensor
except ImportError as e:
    logging.error("Missing validitysensor Python modules. Ensure the core package is installed.")
    logging.error("Install with: pip install -e . --break-system-packages")
    sys.exit(1)

def main():
    print("=" * 60)
    print(" Validity 138a:00ab Custom Initialization Protocol ")
    print("=" * 60)

    # 1. Open Connection to USB Bus
    logging.info("Accessing USB subsystem...")
    try:
        usb.open()
        device_product_id = usb.dev.idProduct
        logging.info(f"Target device acquired: VID: 0x138a | PID: {hex(device_product_id)}")
    except Exception as e:
        logging.error(f"Cannot open device interface. Check permissions or service lock. Error: {e}")
        sys.exit(1)

    # 2. Perform Hardware Bus Reset
    logging.info("Issuing hardware bus reset command...")
    try:
        usb.dev.reset()
        # Allow the micro-controller on the sensor adequate time to re-enumerate
        time.sleep(1.2)
        logging.info("Hardware reset sequence completed.")
    except Exception as e:
        logging.error(f"Hardware reset failed: {e}")
        sys.exit(1)

    # 3. Seed Hardware Configuration Keys (Derived via Host SMBIOS)
    # The EliteBook 840 G5 validation profile
    SYSTEM_PRODUCT = "HP EliteBook 840 G5"
    SYSTEM_SERIAL = "5CG8473PZZ"
    
    logging.info(f"Injecting platform keys bound to {SYSTEM_PRODUCT} [{SYSTEM_SERIAL}]...")
    try:
        tls.tls.set_hwkey(SYSTEM_PRODUCT, SYSTEM_SERIAL)
        logging.info("PSK cryptography engine successfully seeded.")
    except Exception as e:
        logging.error(f"Failed to generate and load PSK keys: {e}")
        sys.exit(1)

    # 4. Open and Bind the Sensor Object
    logging.info("Initializing Secure Sensor Pipeline...")
    try:
        s = sensor.Sensor()
        # Explicit override to bind as a 0xd51 type (equivalent to spoofed 0x199 profile for 00ab)
        s.real_device_type = 0xd51
        
        # Bypassing the aggressive calibration flash-reads if needed (mitigates 0404 state blocks)
        s.skip_calibration = True
        
        logging.info("Opening sensor communications channel...")
        s.open()
        
        print("\n" + "=" * 60)
        print("[✔] SUCCESS: Validity 138a:00ab initialized and securely bound.")
        print("You can now run 'fprintd-enroll' to register your fingerprint.")
        print("=" * 60 + "\n")
        
    except Exception as e:
        logging.error(f"Sensor pipeline initialization halted: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
