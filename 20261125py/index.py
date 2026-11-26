from machine import Pin, PWM
import time

led_pin = 4
button_pin = 0
on_value = 1
off_value = 0
on_time = 0
off_time = 0
pressed_value = 0
period = 0.01
levels = [0, 0.1, 0.3, 0.6, 0.9]
index = 0
was_pressed = False
ratio = 0

led = Pin(led_pin, Pin.OUT, value=off_value)
button = Pin(button_pin, Pin.IN, Pin.PULL_UP)

def led_controler():
    global ratio, on_value, off_value, off_value, off_time
    if ratio > 0:
        led.value(on_value)
        time.sleep(on_time)
        led.value(off_value)
        time.sleep(off_time)



while True:
    if button.value() == pressed_value:
        if was_pressed == False:
            index += 1
            if index > 4:
                index = 0
            
    if button.value() == pressed_value:
        was_pressed = True
    else :
        was_pressed = False
    
    
    led_controler()
    
    raito = levels[index]
    on_time = period * raito
    off_time = period - on_time