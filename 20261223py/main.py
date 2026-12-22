from machine import Pin, PWM, Timer
from bluetooth_ex import Ble

M1 = PWM(Pin(4), freq=10000, duty=0)
M2 = PWM(Pin(5), freq=10000, duty=0)
M3 = PWM(Pin(40), freq=10000, duty=0)
M4 = PWM(Pin(41), freq=10000, duty=0)

current = 0
target = 0                  
flag_1ms = False
isr_cnt = 0

def timer_isr(t):
    global isr_cnt, flag_1ms
    isr_cnt += 1
    flag_1ms = True
    if isr_cnt >= 1000:
        isr_cnt = 0
        
def set_motor(value):
    M1.duty(value)
    M2.duty(value)
    M3.duty(value)
    M4.duty(value)

def deinit_motor():
    set_motor(0)
    M1.deinit()
    M2.deinit()
    M3.deinit()
    M4.deinit()

def motor_control(now, target):
    if now < target:
        now += 1
    elif now > target:
        now -= 1
    return now

def task_1ms():
    global current, target
    if current != target:
        current = motor_control(current, target)
        set_motor(current)
    
def task_10ms():
    global target
    if ble.command:                                 
        if ble.command != "off" and int(ble.command) <= 100:
            target = int(ble.command)
            ble.send(f"목표 속도: {target}%")
        elif ble.command != "off" and int(ble.command) > 100:
            ble.send("너무 빠름")
        elif ble.command == "off":
            ble.send("정지 요청")
            raise KeyboardInterrupt
        else:
            ble.send("모르는 명령: " + ble.command)
        ble.command = ""
    
def extention_timers():
    task_1ms()
    if isr_cnt % 10 == 0:
        task_10ms()
        
tmr = Timer(0)
ble = Ble()
ble.set_bluetooth()
tmr.init(period=1, mode=Timer.PERIODIC, callback=timer_isr)
ble.advertise()

try:
    while True:
        if flag_1ms:
            flag_1ms = False
            extention_timers()
            
except KeyboardInterrupt:
    tmr.deinit()
    deinit_motor()
    ble.deinit()
    print("정지")
