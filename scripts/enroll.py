====================== enroll.py ======================
cat > scripts/enroll.py << 'EOF3'
#!/usr/bin/env python3
from validitysensor.usb import usb
from validitysensor import tls, sensor
import time
print("=== Validity 138a:00ab Driver ===")
usb.open()
print(f"Device opened - PID: {hex(usb.dev.idProduct)}")
usb.dev.reset()
time.sleep(1)
tls.tls.set_hwkey("HP EliteBook 840 G5", "5CG8473PZZ")
print("✅ PSK keys loaded")
s = sensor.Sensor()
s.real_device_type = 0xd51
s.open()
print("✅ Sensor initialized successfully!")
print("You can now run: fprintd-enroll")
