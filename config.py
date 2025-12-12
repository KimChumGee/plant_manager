import board

# === 1. 사용자 설정 (API 키)
GEMINI_API_KEY = "YOUR_API_KEY" 


# === 2. 온습도 센서 (DHT22) 설정 ===
# GPIO 22번 핀 사용
# adafruit 라이브러리는 'board.D22' 형식을 사용
DHT_PIN = board.D22


# === 3. LCD (16x2) 핀 설정 (BCM 번호) ===
# SPI(9,11번) 및 부저(4번)와 충돌하지 않는 안전한 핀으로 변경
LCD_RS = 27  
LCD_E  = 17  

# LCD 데이터 핀 (8비트 모드) - D0 ~ D7
LCD_DATA = [6, 12, 13, 16, 19, 20, 26, 21]

LCD_WIDTH = 16  # LCD 가로 길이 (16글자)


# === 4. 토양 습도 센서 (MCP3208) 설정 ===
# SPI 통신 채널 (확장보드 Analog In 6번)
# 내장된 MCP3208 칩의 6번 채널 사용
SOIL_CHANNEL = 6


# === 5. 기타 하드웨어 설정 ===
# 부저 핀 (BCM 4)
BUZZER_PIN = 4

# 버튼 핀 (BCM 7)
BUTTON_PIN = 7


# === 6. 시스템 설정 ===
# 자동 실행 주기 (초 단위) - 예: 4시간마다 센서 측정 및 AI 자문
CONSULT_INTERVAL = 60 # 테스트를 위해 1분으로 조정