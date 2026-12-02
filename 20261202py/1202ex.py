#읽는 순서 -> 위에서부터 아래로, 여기서부터 24번 줄까지

from machine import Pin, PWM, Timer #**중요** Timer: 오늘 진행한 내용 
import time

led = Pin(4, Pin.OUT, value=0) 
pwm = PWM(led, freq=20000, duty=0)
red = Pin(33, Pin.OUT, value=1)
button = Pin(0, Pin.IN, Pin.PULL_UP)
#여기까지 핀 설정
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
# 여기까지 기본 변수 설정, 읽는 순서 -> 여기서 124번 줄로 이동

def timer_isr(t): #타이머가 작동 할 때 마다 실행하는 부분
    global flag_1ms, base_cnt
    flag_1ms = True #핵심 기능: 타이머가 작동 할 때 마다 설정해둔 'flag_1ms' 라는 이름의 변수가 True가 됨 -> 타이머 작동 체크
    base_cnt += 1 #실행하고 몇 밀리초가 지났는지 기록하는 용도 1밀리초마다 base_cnt에 기록된 숫자가 1씩 증가함
    if base_cnt >= 1000: #타이머가 지나치게 범위를 벗어나지 않게 설정 하는 부분(1000밀리초 == 1초마다 'base_cnt'가 0이 되게해줌)
        base_cnt = 0

#읽는 순서 -> 143번 줄로 이동
        
def get_ratio(index): #현재 밝기 단계를 기준으로, 비율을 계산해주는 단순 기능
    ratio = levels[index]
    return ratio # 이 함수를 호출한 위치에 'ratio'를 남겨달라는 뜻 -> 'ratio'에 들어가는 값: levels(13번 줄에서 설정한 리스트 [0, 0.1, 0.3, 0.6, 0.9]) 중 index와 일치하는 위치의 값
    #읽는 순서 -> 여기서 40번 줄로 이동

def duty_control(ratio): #'get_ratio'가 구해준 [0, 0.1, 0.3, 0.6, 0.9] 중 하나로 duty에 들어갈 값을 구하는 함수
    duty = int(ratio * 1023) # 예) 현재 index가 4라면, 1023의 90%인 920이 duty에 들어감
    return duty #이 함수를 호출한 위치에 'duty'를 남겨줌
    #읽는 순서 -> 여기서 77번 줄로 이동

def ramp_control(now, target): #'duty' 값이 1씩 변경되게 하기 위한 함수
    if now < target: #현재 밝기와 목표 밝기를 체크해 한 단계씩 변경
        now += 1
    elif now > target:
        now += -1
    return now #변경된 밝기를 ramp_control 자리에 돌려줌

    #읽는 순서 -> 여기서 87번 줄로 이동


def debounce_control(now): #주요기능: 오동작을 방지하기 위해 유효한 입력인지 체크하는 부분
    global raw_last, stable, since
    raw = button.value() #버튼의 상태를 raw라는 이름으로 저장: 눌렀으면 0, 안눌렀으면 1
    if raw != raw_last: #버튼의 상태가 바뀌었는지 기록하는 부분. 버튼의 상태가 바뀌면 작동하는 부분
        raw_last = raw #바뀐 버튼의 상태를 저장해줌
        since = now #버튼이 바뀐 시간을 저장해줌
    elif time.ticks_diff(now, since) >= DEBOUNCE_MS: #오동작을 방지하기 위해 입력이 20밀리초(DEBOUNCE_MS에 저장해둔 시간) 이상 지속되었는지 체크하는 부분 
        stable = raw #입력이 20밀리초 이상 지속되었다면, 유효한 입력이라 판단하고 입력값을 'stable'에 저장함
    return stable #버튼의 상태를 돌려줌 -> 유효한 입력이 있었다면 변경된 값, 아니라면 기존 값
    
    #읽는 순서 -> 여기서 71번 줄로 이동

def task_button(): #주요 기능: 이 부분이 하드웨어 타이머 10밀리초마다 실행하는 부분 -> 반환값 없음, 기존의 변수의 수치만 변경함
    global index, was_pressed, target
    stable_value = debounce_control(time.ticks_ms()) #현재 기계에 기록된 시간정보와 함께 'debounce_control'함수를 실행 시켜 주는 기능
    #읽는 순서 -> 여기서 55번 줄로 이동
    if stable_value == 0 and was_pressed == False: #버튼을 누른 상태인지와, 버튼을 계속 누르고 있는 상태인지 체크하는 부분 -> 버튼을 한 번 누를때마다 한번씩만 작동하도록 하는 부분
        index +=1 #조건을 둘 다 만족하면 == 버튼을 누를때마다 한번씩, 밝기를 바꿔달라는 내용.
        if index >= len(levels): #밝기가 4단계일 때 한번 더 눌렀을때 밝기를 0단계로 바꿔주는 부분
            index = 0
        target = duty_control(get_ratio(index)) #주요 기능: 바뀐 밝기 단계에 따라, 설정해야 할 duty 값을 구하는 기능
        #읽는 순서 -> 여기서 35번 줄로 이동
        #'duty_control'함수가 실행되고 남은 계산 결과가 'target' 이라는 이름으로 저장됨 -> 바꿔야 할 밝기 값
    was_pressed = stable_value == 0 #최종적으로 'was_pressed'라는 이름에 'stable_value == 0' 의 연산결과를 대입 버튼이 눌린 상태라면 True, 아니면 False
    #읽는 순서 -> 여기서 118번 줄로 이동

def task_ramp(): #주요 기능: 이 부분이 하드웨어 타이머 1밀리초마다 실행하는 부분
    global current #현재 밝기를 체크
    current = ramp_control(current, target) #현재 밝기를 갱신하기 위해 'ramp_control' 함수로 이동하라는 뜻
    #'ramp_control'함수가 받아온 값을 변수 current에 저장. 'current': 지금 밝기를 기억하는 변수
    #읽는 순서 -> 45번 줄로 이동
    
    pwm.duty(current) #ramp_control이 준 값으로 밝기를 바꾸는 부분.
    #읽는 순서 -> 116번 줄로 이동

def task_red_blink(): #주요기능: 이 부분이 하드웨어 타이머 100밀리초마다 실행하는 부분
    red.value(1 - red.value()) #빨간 램프를 켜져있으면 끄고, 꺼져있으면 킴
    #읽는 순서 -> 120번 줄로 이동

def task_status(): #주요기능: 이 부분이 하드웨어 타이머 500밀리초마다 실행하는 부분
    print("단계", index, "목표 밝기", target) #현재 단계와 목표 밝기를 출력해줌
    #읽는 순서 -> 160번 줄로 이동

def ext_timer_1ms(): #타이머가 1밀리초 작동할 때 마다 실행하는 함수 -> 다른 함수로 이동시켜주는 기능만 존재
    task_ramp() #읽는 순서 -> 81번 줄로 이동
    

def ext_timer_10ms(): #타이머가 10밀리초 작동할 때 마다 실행하는 함수 -> 다른 함수로 이동시켜주는 기능만 존재
    task_button() #읽는 순서 -> 67번 줄로 이동


def ext_timer_100ms(): #타이머가 100밀리초 작동할 때 마다 실행하는 함수 -> 다른 함수로 이동시켜주는 기능만 존재
    task_red_blink() #읽는 순서 -> 90번 줄로 이동
    
    
def ext_timer_500ms(): #타이머가 500밀리초 작동할 때 마다 실행하는 함수 -> 다른 함수로 이동시켜주는 기능만 존재
    task_status() #읽는 순서 -> 94번 줄로 이동
    

def extension_timers(): #타이머 작동 체크 한번마다, 몇 밀리초가 지났는지 체크해 어떤 기능이 실행될 지 알려주는 함수
    ext_timer_1ms() #타이머가 실행된지 1밀리초가 될 때 마다 이 부분 실행 -> 98번 줄로 이동
    if base_cnt % 10 == 0: 
        ext_timer_10ms() #타이머가 실행된지 10밀리초가 될 때 마다 이 부분 실행 -> 102번 줄로 이동
    if base_cnt % 100 == 0:
        ext_timer_100ms() #타이머가 실행된지 100밀리초가 될 때 마다 이 부분 실행 -> 106번 줄로 이동
    if base_cnt % 500 == 0:
        ext_timer_500ms() #타이머가 실행된지 500밀리초가 될 때 마다 이 부분 실행 -> 110번 줄로 이동


tmr = Timer(0) #오늘 핵심 기능

# Timer: 하드웨어에 시간을 기록하는 기능(타이머)를 사용하겠다는 뜻.
# tmr 이라는 변수에 하드웨어 타이머 0번을 할당하겠다는 뜻 (이 코드에서 앞으로 tmr은 하드웨어 타이머 0번 이라는 뜻)

# 왜 사용하는가?
# 코드는 실행 할 내용이 길어지면 설계 당시 기대한 시간과 실제 프로그램이 작동하는 시간이 달라질 수 있음
# 프로그램이 여러 줄을 시행하다 보면, 딜레이가 쌓이기 때문.

tmr.init(period=1, mode=Timer.PERIODIC, callback=timer_isr) #위에서 할당한 하드웨어 타이머 0번에 상세한 기능을 넣는 부분

# tmr: 하드웨어 타이머 0번의 이름(자유롭게 변경 가능)
# init: 하드웨어 타이머에 상세한 기능을 설정하는 함수의 이름
# period=1: 타이머의 간격을 설정하는 부분(period: 밀리초) -> period=1: 타이머가 1밀리초마다 작동한다는 뜻
# mode=Timer.PERIODIC: 타이머가 어떤 식으로 작동할지 설정하는 부분 -> Timer.PERIODIC: 타이머가 반복해서 작동한다는 뜻
# callback=timer_isr: 타이머가 궁극적으로 어떤 기능을 할건지 설정하는 부분 -> 타이머가 작동할 때 마다 'timer_isr' 라는 이름의 함수를 작동시켜 달라는 뜻

# 읽는 순서 -> 여기서 26번 줄로 이동

try:
    while True:
        if flag_1ms: #타이머가 한번 작동할 때 마다 실행시켜 주는 부분 -> 타이머 작동 한번마다 한번씩만 작동함
            flag_1ms = False #타이머 작동 체크를 원래대로 돌려둠
            extension_timers() #타이머 작동 체크 한번 당 한번씩 이름이 'extention_timers' 함수를 실행시켜줌

#읽는 순서 -> 여기서 114번 줄로 이동

except KeyboardInterrupt: #정지 처리용 -> 프로그램을 정지시킬 경우 램프를 끄고 정지되었다는 안내메세지를 내보내줌
    tmr.deinit()
    pwm.duty(0)
    red.value(1)
    print("정지")




# 결론
# 이 프로그램은 tmr 기능을 이용해, 하드웨어 타이머 1밀리초마다 시간을 기록, 일정 시간마다 정해둔 동작을 출력해준다.
# 프로그램이 하는 기능
# 1밀리초마다 현재 밝기와 목표 밝기를 비교해서 'current'에 저장된 현재 밝기가 'target'에 저장된 목표 밝기가 될 때 까지 1씩 키우거나 줄여준다.
# 10밀리초마다 버튼이 눌렸는지 체크, 오동작과 연속동작을 방지해둔 부분을 통과한다면 버튼을 동작시켜준다.
# 버튼이 동작한다면, 밝기를 정해둔 순서대로 0단계(꺼짐) 부터 4단계(90%)까지 순서대로 바꿔준다.
# 100밀리초가 지날때 마다 붉은 램프를 깜빡여준다.
# 500밀리초가 지날때 마다 현재 밝기 단계와, 목표 밝기를 출력해준다.