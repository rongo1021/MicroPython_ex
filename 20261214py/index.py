import bluetooth, time
from machine import Pin, PWM

NAME = "CAM-DW201-이대영"
red = Pin(33, Pin.OUT, value=1)

def make_payload(name):
    flags = bytes([2, 0x01, 0x06])
    n = name.encode()
    full = bytes([len(n) + 1, 0x09]) + n
    return flags + full

ble = bluetooth.BLE()
ble.active(True)
ble.gap_advertise(100_000, adv_data=make_payload(NAME))
red.value(0)                                   
print("이름 알리는 중:", NAME)

try:
    while True:
        time.sleep_ms(500)
except KeyboardInterrupt:
    ble.gap_advertise(None)
    ble.active(False)
    red.value(1)
    print("정지")