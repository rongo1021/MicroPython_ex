from machine import Pin, PWM
import time


button_pin = 0
flash_pin = 4
pressed_value = 0
duty_value = 0


button = Pin(button_pin, Pin.IN, Pin.PULL_UP)
flash = PWM(flash_pin, freq=1023, duty=duty_value)


while True:
    if button.value() == pressed_value:
        while duty_value^1023:
            flash.duty(duty_value)
            duty_value += 33
            time.sleep(0.1)
        while duty_value == 1023 and button.value() == pressed_value:
            flash.duty(duty_value)
            time.sleep(0.5)
    else:
        while duty_value^0:
            flash.duty(duty_value)
            duty_value += -33
            time.sleep(0.1)
        flash.duty(duty_value)
        time.sleep(0.5)
        