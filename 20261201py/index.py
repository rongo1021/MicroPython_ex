from machine import Pin, PWM #모듈 가져오기(하드웨어 구동)
import time #모듈 가져오기(시간 설정)

LED_PIN = 4 #상수(변하지 않는 값) 설정: led의 핀 위치 지정에만 사용
BUTTON_PIN = 0 #상수 설정: 버튼의 위치 지정에만 사용
DEBOUNCE_MS = 70 #상수 설정: 연속 동작 방지에만 사용 

index = 0 #변수 설정, 버튼 입력 시 변하는 값 저장용
levels = [0, 0.1, 0.3, 0.6, 0.9] #변수 설정, index가 바뀜에 따라 앞쪽부터 순서대로 값을 나타냄.
was_pressed = False #변수 설정, 버튼이 눌렸는지 체크하는 용도
current = 0 #변수 설정, 현재 상태 저장용

led = Pin(LED_PIN, Pin.OUT, value=0) #led핀 작동 설정: 핀의 번호는 4(LED_PIN)번 이며, 이 핀은 신호를 내보내는 용도이며, 기본값은 0(꺼짐) 으로 한다는 뜻.
pwm = PWM(led, freq = 20000, duty=0) #led핀의 작동 방식 설정: 이 핀은 주파수(1초당 몇번 깜빡이는가)를 기준으로 작동하는 핀이며, 초당 2만번 동작한다는 뜻
#duty의 의미 = 켜져있는시간과 꺼져 있는 시간의 비율을 1024개로 나누어서 관리하겠다는 뜻. duty가 0이면, 현재 1024등분한 조각 중 켜져 있는것이 0개, 꺼져 있는것이 1024개 있다는 뜻
button = Pin(BUTTON_PIN, Pin.IN, Pin.PULL_UP) #버튼의 작동 방식 설정: 핀의 번호는0(BUTTON_PIN)번 이며, 이 핀은 신호를 받아들이는 용도이며, 저항을 통해 버튼을 누르지 않은 상태를 1, 버튼을 누른 상태를 0으로 받아들이게 한다는 뜻
raw_last = button.value() #변수 설정: 마지막 버튼의 동작 상태를 'raw_last' 라고 하겠다는 뜻
stable = 1 #변수 설정: 버튼 오동작 방지용으로 넣어두는 체크용 변수
since = time.ticks_ms() #변수 설정: 현재 틱을 숫자로 바꾸어주는 time.ticks_ms()을 이용해서 특정한 값을 저장

def debounce_control(now): #함수 설정: 키 오동작을 방지 하는 부분
    global raw_last, stable, since #외부 변수 사용 설정: 설정한 변수 세개를 가져온다는 뜻
    raw = button.value() #함수 내부에서만 사용할 변수 설정: 버튼의 입력상태를 이 함수 내부에서 'raw' 라고 하겠다는 뜻
    if raw != raw_last: #조건문 설정: 새로 설정한 입력값과 마지막 입력이 다른지 체크
        raw_last = raw #현재 버튼의 상태를 마지막 버튼 동작 상태에 저장하겠다는 뜻
        since = now #위에 저장한 time.ticks_ms()로 구한 값을, 새로 time.ticks_ms()가 구한 값으로 교체하겠다는 뜻
    #결과적으로 현재 버튼의 상태가 마지막으로 입력한 버튼의 상태와 다르다면, raw_last와, since에 새로 업데이트 하겠다는 뜻
    elif time.ticks_diff(now, since) >= DEBOUNCE_MS: #else if 조건문 설정: 입력의 상태가 바뀌지 않았다면 다음으로 체크해보겠다는 뜻
    #버튼의 입력상태가 변하지 않는다면, since값은 변화하지 않기 때문에, 언젠가 차이가 70보다 커지는 시점이 옴.
        stable = raw #since와 now의 값이 70이상 차이나는 시점에만 변경된 버튼의 상태를 돌려주기 위해, 출력할 변수의 이름을 설정해줌
    return stable #함수가 어떤 값을 남길건지 설정

def button_control(): #함수 설정: 버튼의 입력값을 처리하는 부분
    global was_pressed, index #외부 변수 사용 설정: 버튼이 눌렸는지 체크, 버튼 입력시 바꿔줄 값을 함수 안에서도 사용한다는 뜻
    stable_value = debounce_control(time.ticks_ms()) #위의 함수를 사용: 함수에 넣어 줄 값: 현재 틱을 숫자로 나타내주는 time.ticks_ms()
    # 결과적으로 이 함수에서 사용할 stable_value가 debounce_control가 뱉어주는 값(stable)이 된다는 뜻
    # 위의 함수를 거치고 나온 값은, 같은 값이 70ms 이상 입력되었을 경우에만, 0(버튼 누름), 1(버튼 뗌)이 된다.
    if stable_value == 0: #조건문 설정: 버튼을 눌렀을 때 동작하게 한다.
        if was_pressed == False: #직전 동작상태 저장용, 버튼을 계속 누르고 있는 상태가 아닐때만 진행된다는 뜻
            index += 1 # 근본적으로 버튼을 눌렀을 때 원하는 동작: 밝기범위를 나타내는 index를 하나 늘려준다. 
            if index >= len(levels): #범위를 벗어나는 경우를 방지하기 위한 동작: index가 너무 커진다면 초기화 시킨다.
                index = 0 #인덱스 초기화
    if stable_value == 0: #다시한번 조건문 설정: 버튼을누른 상태 체크하는 용도
        was_pressed = True #버튼을 누르고 있는 상태라고 저장하는 용도(동작 방지용)
    else: #버튼을 뗀 상태가 감지된 경우
        was_pressed = False #버튼을 마지막으로 작동한 상태를 버튼을 뗀 상태라고 업데이트 해줌
    return index #최종적으로, 오동작감지를 전부 통과하고, 버튼을 계속 누르고 있는게 아닌, 새로 입력했을 때에만 작동하도록 체크해서, 제대로 작동한 경우 값을 준다.

def get_ratio(index): #함수 설정: 밝기를 기준표에서 고르도록 하는 역할
    ratio = levels[index] #변수 설정: 입력된 index값을 통해 비율을 얼마로 할지 levels에서 값을 찾아 ratio라는 이름으로 저장한다.
    return ratio #위에서 구한 ratio(리스트 levels에 있는 값 중 하나)를 이 함수가 호출된 위치에 남긴다.

def duty_control(ratio): #함수 설정: 위 함수에서 구해진 비율을 바탕으로, duty 값을 구하는 역할
    duty = int(ratio * 1023) # 0부터 1023까지 총 1024단계중 몇 %가 켜져있을지 정해 duty라는 이름에 저장해둔다. ex 0.5 절반인 511개(값은 정수여야함) 를 duty에 저장한다.
    return duty #최종적으로, 이 함수가 호출된 위치에 duty값을 반환한다.

def ramp_control(now, target): #함수 설정: 위에서 구한 목표값을 현재값과 비교해 천천히 바뀌도록 해준다.
    if now < target: #현재 밝기가 목표보다 작다면 단계별로 켜지게 해준다.
        now += 1
    elif now > target: #현재 밝기가 목표보다 크다면 단계별로 작아지게 해준다.
        now += -1
    return now #현재단계를 함수가 호출된 위치에 뱉어준다.

while True: #이 부분이 프로그램을 실행시켰을 때 계속 동작하는 부분
    target = duty_control(get_ratio(button_control()))
    
    #계속 반복하면서 버튼 상태가 바뀌었는지 체크한다.
    
    #함수를 한 단계씩 풀어보면 다음과 같다.
    #버튼이 눌리지 않은 경우(button.value(1))
    #button_control을 호출하면, 바로 debounce_control 호출된다.  
    #debounce_control은, 마지막으로 저장해둔 버튼의 상태와 지금 버튼의 상태가 같은지 체크한다.
    #다른경우, 새로운 상태를(밀리초 단위의 현재시간, 새 버튼의 상태)를 저장해둔다.
    #이 경우, stable의 값이 바뀌지 않아서, 
    #같은 경우, 다음으로, 이 상태가 얼마나 유지되었는지 체크한다. 
    
    current = ramp_control(current, target)
    pwm.duty(current)
    
    time.sleep_ms(1)
    #가장 먼저 이 줄 부터 확인한다. 이 프로램은 1밀리초마다 반복하도록 한다.