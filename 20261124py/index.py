from machine import Pin, PWM
import time

led_pin = 4
button_pin = 0
on_value = 1
off_value = 0
pressed_value = 0
period = 0.02
levels = [0.1, 0.3, 0.6, 0.9]
index = 0
was_pressed = False

led = Pin(led_pin, Pin.OUT, value=off_value)
button = Pin(buttin_pin, Pin.IN, Pin.PULL_UP)

while True:
    if button.value() == pressed_value:
        index += 1
        if index > 3:
            idex = 0
    was_pressd = button.value == pressed_value
    raito = levels[index]
    on_time = period * raito
    off_time = period - on_time
    
    led.value(on_value)
    time.sleep(on_time)
    led.value(off_value)
    time.sleep(off_time)
    
    