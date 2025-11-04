# 파일명: weather_app.py

import streamlit as st
import requests
import pandas as pd
import datetime

# -----------------------------------------------------
# 💡 2단계에서 검증된 핵심 API 함수 (그대로 복사)
# -----------------------------------------------------

API_URL = "https://api.open-meteo.com/v1/forecast"

def get_weather_data(latitude, longitude):
    """
    위도와 경도를 받아 Open-Meteo API에서 시간별 날씨 데이터를 가져오는 함수.
    """
    
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        "timezone": "Asia/Seoul",
        "forecast_days": 1 # 오늘 하루 예보
    }

    try:
        response = requests.get(API_URL, params=params, timeout=10)
        
        if response.status_code == 200:
            raw_data = response.json()
            
            # 데이터 가공 로직
            hourly_data = raw_data.get('hourly', {})
            df = pd.DataFrame(hourly_data)
            
            if 'time' in df.columns:
                df['time'] = pd.to_datetime(df['time'])
                df = df.set_index('time')
                return df, "" # 성공 시 DataFrame과 빈 메시지 반환
            else:
                return pd.DataFrame(), "⚠️ API 응답에 시간 데이터가 포함되어 있지 않습니다."
        
        else:
            return pd.DataFrame(), f"❌ API 호출 실패. 상태 코드: {response.status_code}"

    except requests.exceptions.RequestException as e:
        return pd.DataFrame(), f"❌ 네트워크 오류 발생: {e}"

# -----------------------------------------------------
# 💡 Streamlit UI (사용자 인터페이스) 시작
# -----------------------------------------------------

st.set_page_config(layout="wide")
st.title("☀️ Open-Meteo 날씨 대시보드")
st.markdown("---")

# 서울 기본값 설정
default_lat, default_lon = 37.5665, 126.9780

# 1. 사용자로부터 위도와 경도 입력받기
col1, col2 = st.columns(2)
with col1:
    # st.number_input: 사용자가 숫자만 입력할 수 있도록 합니다.
    latitude = st.number_input("위도 (Latitude):", min_value=-90.0, max_value=90.0, value=default_lat, format="%.4f")
with col2:
    longitude = st.number_input("경도 (Longitude):", min_value=-180.0, max_value=180.0, value=default_lon, format="%.4f")


# 2. 버튼 클릭 시 로직 실행
if st.button("날씨 정보 검색"):
    
    # 3. 로딩 스피너 표시
    with st.spinner(f"({latitude}, {longitude}) 위치의 데이터를 불러오는 중..."):
        
        # 4. 2단계에서 만든 함수 호출
        df_weather, status_message = get_weather_data(latitude, longitude)
    
    # 5. 결과에 따른 UI 표시
    if not df_weather.empty:
        st.success(f"✅ 검색 완료. {status_message}")
        
        # A. 지도에 위치 표시 (Streamlit의 지도 위젯 사용)
        location_data = pd.DataFrame({
            'lat': [latitude],
            'lon': [longitude]
        })
        st.subheader("검색 위치")
        st.map(location_data, zoom=10)

        # B. 시간별 데이터 테이블 표시
        st.subheader("시간별 예보 (온도, 습도, 풍속)")
        # 인덱스(시간)를 일반 컬럼으로 변환 후 표시
        df_display = df_weather.reset_index().rename(columns={'time': '시간'})
        st.dataframe(df_display, use_container_width=True)
        
        # C. 온도 변화 차트 표시 (데이터 시각화)
        st.subheader("시간별 온도 변화 (2m)")
        st.line_chart(df_weather['temperature_2m'])

    else:
        st.error(status_message)