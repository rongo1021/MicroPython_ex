from machine import Pin, PWM, Timer 
import time

led = Pin(4, Pin.OUT, value=0) 
pwm = PWM(led, freq=20000, duty=0)
red = Pin(33, Pin.OUT, value=1)
button = Pin(0, Pin.IN, Pin.PULL_UP)

DEBOUNCE_MS = 20

levels = [0, 0.1, 0.3, 0.6, 0.9]
index = 0
was_pressed =False
current = 0
target = 0
raw_last = 1
stable = 1
since = 0

flag_1ms = False
base_cnt = 0


def timer_isr(t):
    global flag_1ms, base_cnt
    flag_1ms = True
    base_cnt += 1
    if base_cnt >= 1000:
        base_cnt = 0
        
        
def get_ratio(index):
    ratio = levels[index]
    return ratio


def duty_control(ratio):
    duty = int(ratio * 1023)
    return duty


def ramp_control(now, target):
    if now < target:
        now += 1
    elif now > target:
        now += -1
    return now


def debounce_control(now):
    global raw_last, stable, since
    raw = button.value()
    if raw != raw_last:
        raw_last = raw
        since = now
    elif time.ticks_diff(now, since) >= DEBOUNCE_MS:
        stable = raw
    return stable
        

def task_button():
    global index, was_pressed, target
    stable_value = debounce_control(time.ticks_ms())
    if stable_value == 0 and was_pressed == False:
        index +=1
        if index >= len(levels):
            index = 0
        target = duty_control(get_ratio(index))
    was_pressed = stable_value == 0


def task_ramp():
    global current
    current = ramp_control(current, target)
    pwm.duty(current)


def task_red_blink():
    red.value(1 - red.value())
    

def task_status():
    print("단계", index, "목표 밝기", target)


def ext_timer_1ms():
    task_ramp()
    

def ext_timer_10ms():
    task_button()


def ext_timer_100ms():
    task_red_blink()
    
    
def ext_timer_500ms():
    task_status()
    

def extention_timers():
    ext_timer_1ms()
    if base_cnt % 10 == 0:
        ext_timer_10ms()
    if base_cnt % 100 == 0:
        ext_timer_100ms()
    if base_cnt % 500 == 0:
        ext_timer_500ms()


tmr = Timer(0)
tmr.init(period=1, mode=Timer.PERIODIC, callback=timer_isr)

try:
    while True:
        if flag_1ms:
            flag_1ms = False
            extention_timers()
except KeyboardInterrupt:
    tmr.deinit()
    pwm.duty(0)
    red.value(1)
    print("정지")