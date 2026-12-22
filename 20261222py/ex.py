from machine import Pin, PWM, Timer
import bluetooth, time

M1 = PWM(Pin(4), freq=10000, duty=0)
M2 = PWM(Pin(5), freq=10000, duty=0)
M3 = PWM(Pin(40), freq=10000, duty=0)
M4 = PWM(Pin(41), freq=10000, duty=0)

NAME = "CAM-DW201-이대영"
UART = bluetooth.UUID("6E400001-B5A3-F393-E0A9-E50E24DCCA9E")
TX = (bluetooth.UUID("6E400003-B5A3-F393-E0A9-E50E24DCCA9E"), bluetooth.FLAG_NOTIFY)
RX = (bluetooth.UUID("6E400002-B5A3-F393-E0A9-E50E24DCCA9E"), bluetooth.FLAG_WRITE | bluetooth.FLAG_WRITE_NO_RESPONSE)
SERVICE = (UART, (TX, RX))

ble = bluetooth.BLE()
ble.active(True)
((tx_handle, rx_handle),) = ble.gatts_register_services((SERVICE,))

current = 0
target = 0  
conn = None
command = ""                  
flag_1ms = False
isr_cnt = 0

def make_payload(name):
    n = name.encode()
    return bytes([2, 0x01, 0x06]) + bytes([len(n) + 1, 0x09]) + n

def advertise():
    ble.gap_advertise(100_000, adv_data=make_payload(NAME))

def ble_irq(event, data):
    global conn, command
    if event == 1:                             
        conn = data[0]
        print("연결")
    elif event == 2:                            
        conn = None
        print("끊김")
        advertise()
    elif event == 3:                            
        command = ble.gatts_read(rx_handle).decode().strip()
        
def send(msg):
    print(msg)
    if conn is not None:
        ble.gatts_notify(conn, tx_handle, msg.encode())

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
    global command, target
    if command:                                 
        if command != "off" and int(command) <= 100:
            target = int(command)
            send(f"목표 속도: {target}%")
        elif command != "off" and int(command) > 100:
            send("너무 빠름")
        elif command == "off":
            send("정지 요청")
            raise KeyboardInterrupt
        else:
            send("모르는 명령: " + command)
        command = ""
    
def extention_timers():
    task_1ms()
    if isr_cnt % 10 == 0:
        task_10ms()
        
ble.irq(ble_irq)        
tmr = Timer(0)
tmr.init(period=1, mode=Timer.PERIODIC, callback=timer_isr)
advertise()
print("광고중:", NAME)

try:
    while True:
        if flag_1ms:
            flag_1ms = False
            extention_timers()
            
except KeyboardInterrupt:
    tmr.deinit()
    deinit_motor()
    ble.irq(None)
    ble.gap_advertise(None)
    ble.active(False)
    print("정지")