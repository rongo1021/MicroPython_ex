from machine import Pin, PWM
import time

LED_PIN = 4
BUTTON_PIN = 0
index = 0
levels = [0, 0.1, 0.3, 0.6, 0.9]
was_pressed = False

led = Pin(LED_PIN, Pin.OUT, value=0)
pwm = PWM(led, freq = 16000, duty=0)
button = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP)
base_freq = 8000

def button_control():
    global was_pressed, index
    if button.value() == 0:
        if was_pressed == False:
            index += 1
            if index > 4:
                index = 0
    if button.value() == 0:
        was_pressed = True
    else:
        was_pressed = False
    return index

def pwm_control(index):
    ratio = levels[index]
    freq = int(base_freq * (1 - ratio))
    duty = int(ratio*1023)
    return freq, duty


while True:
    f, d = pwm_control(button_control())
    pwm.freq(f)
    pwm.duty(d)