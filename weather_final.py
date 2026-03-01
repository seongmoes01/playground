from flask import Flask, render_template
import requests

app = Flask(__name__)

API_KEY = "fe1f2ac314b701d511deba080e04e3d5"
CITY = "Daejeon"
LAT = 36.325   # 대전 위도
LON = 127.420  # 대전 경도

def get_weather():
    weather_url = f"http://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric&lang=kr"
    data = requests.get(weather_url).json()
    return data["main"]["temp"], data["main"]["humidity"], data["weather"][0]["description"]

def get_air():
    air_url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={LAT}&lon={LON}&appid={API_KEY}"
    data = requests.get(air_url).json()
    return data["list"][0]["components"]["pm10"]

def calculate_index(temp, humidity, pm10, weather_desc):
    # 기본 점수를 100점으로 설정
    score = 100
    details = []
    if pm10 > 80:
        details.append("미세먼지가 매우 나빠요! 호흡기 건강을 위해 오늘은 실내에서 놀아요.")
        score -= 40
    elif pm10 > 50:
        details.append("미세먼지 농도가 조금 높아요. 마스크를 꼭 쓰고 조심해서 놀아야 해요.")
        score -= 20
    elif pm10 > 30:
        details.append("미세먼지가 보통 수준이지만, 예민한 친구들은 주의가 필요해요.")
        score -= 10

    # 2. 기온 상세 체크
    if temp > 30:
        details.append("기온이 너무 높아서 금방 지칠 수 있어요. 시원한 교실이 최고예요!")
        score -= 30
    elif temp < 0:
        details.append("기온이 영하로 떨어졌어요! 너무 추워서 감기에 걸리기 쉬워요.")
        score -= 30
    elif temp < 10:
        details.append("날씨가 쌀쌀하니 따뜻하게 입고 나가야 해요.")
        score -= 10

    # 3. 습도 상세 체크
    if humidity > 85:
        details.append("습도가 너무 높아 땀이 잘 마르지 않고 찝찝해요.")
        score -= 10
    elif humidity < 20:
        details.append("공기가 너무 건조해서 목이 따끔거릴 수 있어요.")
        score -= 10

    # 4. 날씨 상태(비/눈) 체크
    if "비" in weather_desc:
        details.append("비가 와서 운동장이 미끄러워요. 넘어지면 크게 다칠 수 있어요.")
        score -= 50
    elif "눈" in weather_desc:
        details.append("눈 때문에 바닥이 미끄럽고 옷이 젖을 수 있어요.")
        score -= 50
    
    # 최종 점수 계산
    score = max(0, score)

    # 등급 설정
    if score >= 90: grade = "A 🏆"
    elif score >= 70: grade = "B 😊"
    elif score >= 50: grade = "C 😐"
    else: grade = "D 🚫"
    
    return score, grade, details

@app.route("/")
def index():
    temp, humidity, weather_desc = get_weather()
    pm10 = get_air()
    score, grade, details = calculate_index(temp, humidity, pm10, weather_desc)
    
    return render_template("index.html", score=score, grade=grade, details=details, 
                           temp=temp, humidity=humidity, pm10=pm10, weather_desc=weather_desc)

if __name__ == "__main__":
    app.run(debug=True)