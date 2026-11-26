from machine import Pin, PWM

LED_PIN = 4

pwm = PWM(Pin(LED_PIN), freq=5, duty=0)
pwm.duty(512)