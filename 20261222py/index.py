from machine import Pin, PWM
import time

M1 = PWM(Pin(4), freq=10000, duty=0)
M2 = PWM(Pin(5), freq=10000, duty=0)
M3 = PWM(Pin(40), freq=10000, duty=0)
M4 = PWM(Pin(41), freq=10000, duty=0)

def set_motor(value):
    
    if isinstance(value, int):
        M1.duty(value)
        M2.duty(value)
        M3.duty(value)
        M4.duty(value)
        stime.sleep(3)
        
    elif value == "off":
        M1.deinit()
        M2.deinit()
        M3.deinit()
        M4.deinit()
        
    print(value)
    
    
try:
    while True:
        set_motor(0)
        set_motor(100)
        
except KeyboardInterrupt:
    set_motor("off")
