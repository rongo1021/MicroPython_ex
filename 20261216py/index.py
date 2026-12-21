from machine import Pin,ADC
import time

adc = ADC(Pin(2))

try:
    while True:
        voltage = adc.read()/849
        
        print(voltage)
        
        time.sleep(1)
        
except KeyboardInterrupt:
    print("off")
        