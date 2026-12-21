from machine import Pin, PWM, Timer
import time

M1_motor = PWM(Pin(4), freq=10000, duty=0)
M2_motor = PWM(Pin(5), freq=10000, duty=0)
M3_motor = PWM(Pin(40), freq=10000, duty=0)
M4_motor = PWM(Pin(41), freq=10000, duty=0)

duty_levels = [0, 0.1, 0.3, 0.6, 0.9]
time_levels = [20, 40, 60, 80, 100]

now_duty_index = 0
now_time_index = 0

duty_index = 0
time_index = 0

duty_target = 0
duty_current = 0

time_target = 1
isr_flag = False
isr_cnt_flag = False
isr_cnt = 0

def timer_isr(t):
    global isr_flag, isr_cnt
    isr_flag = True
    isr_cnt += 1
    if isr_cnt >= 1000:
        isr_cnt = 0
        isr_cnt_flag = True
        
def get_raito(index):
    ratio = duty_levels[index]
    return ratio

def get_duty_target(ratio):
    duty = int(ratio*100)
    return duty

def get_time_target(index):
    target = time_levels[index]
    return target

def duty_control(now, target):
    if now < target:
        now += 1
    elif now > target:
        now -= 1
    return now

def set_motor_duty(current):
    M1_motor.duty(current)
    M2_motor.duty(current)
    M3_motor.duty(current)
    M4_motor.duty(current)
    
def get_next_target():
    global duty_index, time_index, duty_target, time_target, now_duty_index, now_time_index
    next_target = isr_cnt%9
    duty_index += next_target
    if duty_index >= len(duty_levels):
        duty_index %= 5
    if duty_index == now_duty_index:
        duty_index += 1
        if duty_index >= len(duty_levels):
            duty_index = 0
    time_index += next_target
    if time_index >= len(time_levels):
        time_index %= 5
    if time_index == now_time_index:
        time_index += 2
        if time_index >= len(duty_levels):
            time_index = 0
    now_duty_index = duty_index
    now_time_index = time_index
    duty_target = get_duty_target(get_raito(duty_index))
    time_target = get_time_target(time_index)
        
def task_1ms():
    global duty_current, duty_target
    if isr_cnt % time_target == 0:
        if duty_current != duty_target:
            duty_current = duty_control(duty_current, duty_target)
            set_motor_duty(duty_current)
        else:
            get_next_target()

def extention_timers():
    task_1ms()
    if isr_cnt % 500 == 0:
        extention_print()

def extention_print():
    print("속도 단계", duty_index, "목표 속도", duty_target)
    print("시간 단계", duty_index, "현재 단계", time_target)
    print(isr_cnt)

tmr = Timer(0)
tmr.init(period=1, mode=Timer.PERIODIC, callback=timer_isr)

try:
    while True:
        if isr_flag:
            isr_flag = False
            extention_timers()
        
        
except KeyboardInterrupt:
    tmr.deinit()
    M1_motor.deinit()
    M2_motor.deinit()
    M3_motor.deinit()
    M4_motor.deinit()
    print("종료")