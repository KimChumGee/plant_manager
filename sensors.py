# sensors.py
import time
import board
import adafruit_dht
import adafruit_bh1750
from gpiozero import MCP3208
import config

# 전역 변수
dht = None
light_sensor = None
soil_sensor = None

def init_sensors():
    """메인 프로그램에서 하드웨어 설정 후 호출"""
    global dht, light_sensor, soil_sensor
    print("--- 센서 장치 연결 시작 ---")

    # 1. DHT22 (온습도)
    try:
        dht = adafruit_dht.DHT22(config.DHT_PIN)
    except Exception as e:
        print(f"[경고] DHT22 초기화 실패: {e}")
        dht = None

    # 2. BH1750 (조도)
    try:
        i2c = board.I2C()
        light_sensor = adafruit_bh1750.BH1750(i2c)
    except Exception as e:
        print(f"[경고] BH1750 초기화 실패: {e}")
        light_sensor = None

    # 3. MCP3208 (토양습도)
    try:
        soil_sensor = MCP3208(channel=config.SOIL_CHANNEL)
        print(f"MCP3208(SPI) 연결 성공 (CH{config.SOIL_CHANNEL})")
    except Exception as e:
        print(f"[오류] MCP3208 초기화 실패: {e}")
        soil_sensor = None

def get_all_data():
    """연결된 센서값 읽기"""
    # 1. DHT22
    try:
        if dht:
            t = dht.temperature
            h = dht.humidity
        else:
            t, h = None, None
    except RuntimeError:
        t, h = None, None
    except Exception:
        t, h = None, None
    
    # 2. BH1750
    try:
        if light_sensor:
            l = light_sensor.lux
        else:
            l = None
    except Exception:
        l = None
        
    # 3. 토양 습도 (0.0 ~ 1.0 범위로 변경)
    try:
        if soil_sensor:
            # 보기 좋게 소수점 2자리까지만 반올림 (예: 0.08, 0.53)
            s = round(soil_sensor.value, 2)
        else:
            s = -1.0
    except Exception:
        s = -1.0
        
    return {"temp": t, "hum": h, "lux": l, "soil": s}

def close_sensors():
    """종료 시 자원 해제"""
    global soil_sensor, dht
    if soil_sensor:
        soil_sensor.close()
        print("MCP3208 해제 완료")
    if dht:
        dht.exit()