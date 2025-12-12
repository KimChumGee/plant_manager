import time
import RPi.GPIO as GPIO
import config

def init_hardware():
    # LCD 및 부저 핀 설정
    for pin in [config.LCD_RS, config.LCD_E] + config.LCD_DATA:
        GPIO.setup(pin, GPIO.OUT)
    
    GPIO.setup(config.BUZZER_PIN, GPIO.OUT)
    
    # [중요] 8비트 모드 초기화 시퀀스
    time.sleep(0.02)
    _lcd_byte(0x38, False)
    time.sleep(0.005)
    _lcd_byte(0x38, False)
    time.sleep(0.005)
    _lcd_byte(0x38, False)
    
    _lcd_byte(0x0C, False) # 화면 켜기
    _lcd_byte(0x01, False) # 화면 지우기
    time.sleep(0.002)
    _lcd_byte(0x06, False)

def _lcd_byte(bits, mode):
    GPIO.output(config.LCD_RS, mode)
    for i in range(8):
        if i < len(config.LCD_DATA):
            GPIO.output(config.LCD_DATA[i], bool(bits & (1 << i)))
    GPIO.output(config.LCD_E, True)
    time.sleep(0.0005)
    GPIO.output(config.LCD_E, False)
    time.sleep(0.0005)

def lcd_clear():
    _lcd_byte(0x01, False)
    time.sleep(0.002)

def lcd_print(line1, line2=""):
    _lcd_byte(0x80, False)
    for ch in line1.ljust(config.LCD_WIDTH):
        _lcd_byte(ord(ch), True)
    _lcd_byte(0xC0, False)
    for ch in line2.ljust(config.LCD_WIDTH):
        _lcd_byte(ord(ch), True)

def lcd_scroll(line1, line2, delay=0.3):
    """
    스마트 스크롤:
    16자를 넘는 긴 줄만 옆으로 흐르게 하고,
    짧은 줄은 고정된 상태로 보여줍니다.
    """
    width = config.LCD_WIDTH
    
    # 1. 둘 다 짧으면 스크롤 없이 바로 출력하고 함수 종료
    if len(line1) <= width and len(line2) <= width:
        lcd_print(line1, line2)
        return

    # 2. 스크롤 준비 (긴 줄에만 패딩 추가)
    padding = " " * width
    buffer1 = line1 + padding if len(line1) > width else line1.ljust(width)
    buffer2 = line2 + padding if len(line2) > width else line2.ljust(width)
    
    # 3. 더 긴 문장 길이 계산
    len1 = len(buffer1) if len(line1) > width else 0
    len2 = len(buffer2) if len(line2) > width else 0
    max_len = max(len1, len2)
    
    try:
        # 4. 한 칸씩 이동하며 출력
        for i in range(max_len - width + 1):
            
            # 윗줄 처리
            if len(line1) > width:
                disp1 = buffer1[i : i + width]
            else:
                disp1 = buffer1 # 고정

            # 아랫줄 처리
            if len(line2) > width:
                disp2 = buffer2[i : i + width]
            else:
                disp2 = buffer2 # 고정

            lcd_print(disp1, disp2)
            time.sleep(delay)
            
    except KeyboardInterrupt:
        pass

# --- 소리 함수 ---
def play_tone(freq, duration):
    pwm = GPIO.PWM(config.BUZZER_PIN, freq)
    pwm.start(50)
    time.sleep(duration)
    pwm.stop()

def sound_start():
    play_tone(523, 0.1)
    time.sleep(0.05)
    play_tone(659, 0.1)

def sound_end():
    play_tone(784, 0.1)
    time.sleep(0.05)
    play_tone(1046, 0.2)