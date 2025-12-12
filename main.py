import time
import RPi.GPIO as GPIO
import config
import hardware
import sensors
import ai_service

def perform_consultation():
    """통합 컨설팅 프로세스"""
    print("\n[프로세스 시작]")
    hardware.sound_start()
    
    # 1. 측정 중 표시
    hardware.lcd_print("Measuring...", "Please wait")
    
    # 2. 데이터 수집
    data = sensors.get_all_data()
    print(f"센서 데이터: {data}")
    
    # 센서 에러 체크
    # 온도(DHT)가 없고 토양센서도 에러(-1.0)면 연결 문제로 간주
    if data['temp'] is None and data['soil'] == -1.0:
        hardware.lcd_print("Sensor Error", "Check Wiring")
        time.sleep(2)
        return

    # 측정 완료 후 잠시 대기 (Measuring 문구 보여줌)
    time.sleep(1.0)

    # 3. AI 분석 요청 (데이터 보내놓고 기다림)
    hardware.lcd_print("Gemini Thinking...", "")
    advice = ai_service.get_advice(data)
    print(f"AI 조언: {advice}")
    
    # ------------------------------------------------
    # 화면 표시 준비
    # ------------------------------------------------
    # (1) 센서 데이터 문자열 만들기
    t_val = int(data['temp']) if data['temp'] is not None else 0
    h_val = int(data['hum']) if data['hum'] is not None else 0
    s_val = data['soil'] if data['soil'] != -1.0 else 0.0
    l_val = int(data['lux']) if data['lux'] is not None else 0
    
    # 윗줄: 온도/습도, 아랫줄: 조도/토양
    line1_sensor = f"T:{t_val}C H:{h_val}%"
    line2_sensor = f"L:{l_val} S:{s_val}"
    
    # (2) AI 답변 문자열 나누기 (16자 기준)
    advice_top = advice[:16]
    advice_bot = advice[16:]
    
    # ------------------------------------------------
    # [핵심] 3회 반복 루프 (센서 ↔ AI 답변)
    # ------------------------------------------------
    for i in range(3):
        print(f">>> 화면 표시 루프 {i+1}/3")
        
        # [Phase 1] 센서 데이터 (3초 고정)
        hardware.lcd_print(line1_sensor, line2_sensor)
        time.sleep(3) 
        
        # [Phase 2] AI 조언 표시
        # 긴 문장이면 hardware.py가 알아서 스크롤 함
        hardware.lcd_scroll(advice_top, advice_bot, delay=0.3)
        
        # [스마트 대기 시간]
        # 스크롤 없이(짧아서) 바로 끝났다면 3초간 보여줄 시간을 줌
        if len(advice_top) <= 16 and len(advice_bot) <= 16:
            time.sleep(3)
        else:
            # 스크롤을 했다면 다 읽었을 테니 1초만 쉬고 넘어감
            time.sleep(1)

    hardware.sound_end()

def main():
    # 1. GPIO 모드 설정
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(config.BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    
    # 2. 하드웨어 초기화
    hardware.init_hardware()
    
    # 3. ★ 센서 연결 (가장 마지막에 수행!)
    sensors.init_sensors()
    
    last_run = time.time()
    last_btn_state = GPIO.input(config.BUTTON_PIN)
    
    # [타이머용 변수] 이전에 화면에 표시했던 시간(초)을 기억함
    # -1로 초기화해서 실행 되자마자 화면을 그리게 유도
    prev_remaining = -1

    print(f"시스템 가동. {config.CONSULT_INTERVAL}초마다 자동 실행.")
    print(">>> Ctrl+C를 누르면 종료됩니다.")
    
    try:
        while True:
            current_time = time.time()
            
            # --- 1. 버튼 입력 감지 ---
            curr_btn_state = GPIO.input(config.BUTTON_PIN)
            if last_btn_state == 1 and curr_btn_state == 0:
                print(">>> 키패드 입력 감지!")
                perform_consultation()
                time.sleep(0.5) # 디바운싱
                
                # 상담이 끝나면 대기 화면 즉시 갱신을 위해 변수 리셋
                prev_remaining = -1 
                
            last_btn_state = curr_btn_state

            # --- 2. 자동 타이머 확인 ---
            if current_time - last_run >= config.CONSULT_INTERVAL:
                print(">>> 자동 실행 시간 도달!")
                perform_consultation()
                last_run = time.time()
                
                # 상담이 끝나면 대기 화면 즉시 갱신을 위해 변수 리셋
                prev_remaining = -1

            # --- 3. 대기 화면 (남은 시간 카운트다운) ---
            # 남은 시간 계산 (전체주기 - 지난시간)
            elapsed = current_time - last_run
            remaining = int(config.CONSULT_INTERVAL - elapsed)
            
            # 남은 시간이 음수가 되지 않게 방지
            if remaining < 0:
                remaining = 0
            
            # [중요] 1초가 지나서 숫자가 바뀌었을 때만 LCD 갱신 (화면 깜빡임 방지)
            if remaining != prev_remaining:
                # 시:분:초 계산
                m, s = divmod(remaining, 60)
                h, m = divmod(m, 60)
                
                # 윗줄: "Next 03:59:59" 형식
                line1 = f"Next {h:02d}:{m:02d}:{s:02d}"
                # 아랫줄: 안내 문구
                line2 = "Press PB1"
                
                hardware.lcd_print(line1, line2)
                prev_remaining = remaining
            
            # 루프 속도 조절
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n종료 요청됨")
        
    finally:
        print("정리 작업 수행 중...")
        try:
            hardware.lcd_clear()
        except:
            pass
            
        sensors.close_sensors()
        
        # [중요] SPI 충돌 방지를 위해 GPIO.cleanup()은 주석 처리 유지
        # try:
        #     GPIO.cleanup()
        # except:
        #     pass
        
        print("프로그램 종료 완료")

if __name__ == "__main__":
    main()