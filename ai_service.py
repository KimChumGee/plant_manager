# ai_service.py
import google.generativeai as genai
import config

genai.configure(api_key=config.GEMINI_API_KEY)

# 모델 설정 (2.5가 안 되면 gemini-1.5-flash 로 변경)
model = genai.GenerativeModel('gemini-2.5-flash') 

def get_advice(data):
    print(">>> Gemini에게 질문 전송 중...")
    
    # [수정 1] 프롬프트의 토양 습도 설명 변경
    # (0.0=Dry, 1.0=Wet)이라고 명확하게 기준을 알려줍니다.
    prompt = f"""
    Role: Plant Expert. Plant: Phalaenopsis Orchid (호접란).
    Data: Temp {data['temp']}C, Hum {data['hum']}%, Light {data['lux']}lx, Soil {data['soil']} (Range: 0.0=Dry to 1.0=Wet).
    Task: Give a short advice in English for LCD display.
    Examples: "Water me immediately!", "Temperature is too high!", "I'm feeling good."
    """
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
        
    except Exception as e:
        print(f"API Error: {e}")
        return "AI Error"
        