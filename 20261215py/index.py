import bluetooth, time
from machine import Pin, PWM, Timer

NAME = "CAM-DW201-이대영"                         
btn = Pin(0, Pin.IN, Pin.PULL_UP)               
flash = PWM(Pin(42), freq=1000, duty=0)          
red = Pin(46, Pin.OUT, value=1)                                                   

UART = bluetooth.UUID("6E400001-B5A3-F393-E0A9-E50E24DCCA9E")
TX = (bluetooth.UUID("6E400003-B5A3-F393-E0A9-E50E24DCCA9E"), bluetooth.FLAG_NOTIFY)
RX = (bluetooth.UUID("6E400002-B5A3-F393-E0A9-E50E24DCCA9E"),
      bluetooth.FLAG_WRITE | bluetooth.FLAG_WRITE_NO_RESPONSE)
SERVICE = (UART, (TX, RX))

ble = bluetooth.BLE()
ble.active(True)
((tx_handle, rx_handle),) = ble.gatts_register_services((SERVICE,))

current = 0
target = 0  
conn = None
command = ""                                    
btn_last = 1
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
        print("연결됨")
    elif event == 2:                            
        conn = None
        print("끊김 → 다시 이름 알리기")
        advertise()
    elif event == 3:                            
        command = ble.gatts_read(rx_handle).decode().strip()   

ble.irq(ble_irq)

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
        
def ramp_control(now, target):
    if now < target:
        now += 1
    elif now > target:
        now -= 1
    return now
    
def task_1ms():
    global current, target
    if current != target:
        current = ramp_control(current, target)
        flash.duty(current)

def task_10ms():
    global btn_last, command, target
    if command:                                 
        if command != "0" and 0 < int(command) < 1024:
            target = int(command)
            red.value(0)
            send("목표 밝기:" + str(int((int(command)/1023)*100)) + "%")
        elif command == "0":
            target = int(command)
            red.value(1)
            send("플래시: 꺼짐")
        else:
            send("모르는 명령: " + command)
        command = ""                          
    now = btn.value()
    if btn_last == 1 and now == 0:            
        send("보드 버튼 눌림")
    btn_last = now
    
def extention_timers():
    task_1ms()
    if isr_cnt % 10 == 0:
        task_10ms()

tmr = Timer(0)
tmr.init(period=1, mode=Timer.PERIODIC, callback=timer_isr)
advertise()
print("이름 알리는 중:", NAME)

try:
    while True:
        if flag_1ms:
            flag_1ms = False
            extention_timers()
            
except KeyboardInterrupt:
    tmr.deinit()
    ble.irq(None)
    flash.duty(0)
    flash.deinit()
    ble.gap_advertise(None)
    ble.active(False)
    red.value(0)
    print("정지")

