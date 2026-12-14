from machine import Pin, PWM, Timer
import network
import socket
import time

SSID = "DW2F2G" #무선 네트워크 접속 용 SSID
PASSWORD = "00110055" #무선 네트워크 접속 용 비밀번호
DEBOUNCE_MS = 20

levels = [0, 0.1, 0.3, 0.6, 0.9]
index = 0
was_pressed = False
current = 0
target = 0
raw_last = 1
stable = 1
since = 0
flag_1ms = False
base_cnt = 0
web_pressed = False

led= Pin(4, Pin.OUT, value = 0)
pwm = PWM(led, freq=20000, duty=0)
red = Pin(33, Pin.OUT, value = 1)
button = Pin(0, Pin.IN, Pin.PULL_UP)

def timer_isr(t):
    global flag_1ms, base_cnt
    flag_1ms = True
    base_cnt += 1
    if base_cnt >= 1000:
        base_cnt = 0
        
def get_raito(index):
    ratio = levels[index]
    return ratio

def duty_control(ratio):
    duty = int(ratio * 1023)
    return duty

def ramp_control(now, target):
    if now < target:
        now += 1
    elif now > target:
        now -= 1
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

def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(SSID, PASSWORD)
    while not wlan.isconnected():
        time.sleep(0.5)
    return wlan.ifconfig() [0]

def start_server():
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", 80))
    s.listen(1)
    s.setblocking(False)
    return s

def make_page(message):
    return ("HTTP/1.0 200 OK\r\n"
            "Content-Type: text/html; charset=utf-8\r\n\r\n"
            "<html><body><h1>" + message + "</h1>"
            "<p><a href='/next'>다음단계</a></p>"
            "</body></html>")

def task_web():
    global web_pressed
    try:
        conn,addr = server.accept()
    except OSError:
        return
    try:
        request = conn.recv(512).decode()
        parts = request.split(" ")
        path = parts[1] if len(parts) > 1 else "/"
        if path.startswith("/next"):
            web_pressed = True
            message = "다음 단계 요청 받음"
        else:
            message = "현재 단계" + str(index)
        conn.send(make_page(message))
    finally:
        conn.close()

def task_button():
    global index, was_pressed, target, web_pressed
    stable_value = debounce_control(time.ticks_ms())
    if stable_value == 0 and was_pressed == False or web_pressed:
        web_pressed = False
        index += 1
        if index >= len(levels):
            index = 0
        target = duty_control(get_raito(index))
    was_pressed = stable_value == 0
    
def task_ramp():
    global current
    current = ramp_control(current, target)
    pwm.duty(current)
    
def task_red_blink():
    red.value(1 - red.value())
    
def task_status():
    print("단계", index, "목표밝기", target)
    
def ext_timer_1ms():
    task_ramp()
    
def ext_timer_10ms():
    task_web()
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
        
ip = connect_wifi()
print("접속 주소: http://" + ip)
server = start_server()

tmr = Timer(0)
tmr.init(period=1, mode=Timer.PERIODIC, callback=timer_isr)

try:
    while True:
        if flag_1ms:
            flag_1ms = False
            extention_timers()
except KeyboardInterrupt:
    tmr.deinit()
    server.close()
    pwm.duty(0)
    red.value(1)
    print("정지")