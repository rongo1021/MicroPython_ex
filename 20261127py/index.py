from machine import Pin, PWM
import time

LED_PIN = 4
BUTTON_PIN = 0
OFF_VALUE = 0
PRESSED_VALUE = 0
duty = OFF_VALUE
was_pressed = False

led = PWM(LED_PIN, freq=1000, duty=OFF_VALUE)
button = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP)

def led_control():
    if button.value() == PRESSED_VALUE:
        if was_pressed == False:
            duty += 250
            if duty > 1000:
                duty = 0
                
    if button.value() == PRESSED_VALUE:
        was_pressed = True
    else:
        was_pressed = False

while True:
    led.duty(led_control())