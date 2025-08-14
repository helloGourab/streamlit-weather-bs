import os
import json
import requests
import streamlit as st
from streamlit_javascript import st_javascript
from dotenv import load_dotenv
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import pandas as pd

load_dotenv()

BASE_URL = os.getenv("WEATHER_API_BASE_URL")
API_KEY = os.getenv("WEATHER_API_KEY")

# Custom CSS for enhanced styling
st.markdown(
    """
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 20px;
        text-align: center;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
    }
    
    .weather-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin: 1rem 0;
        box-shadow: 0 8px 32px rgba(240, 147, 251, 0.3);
        animation: fadeInUp 0.6s ease-out;
    }
    
    .detail-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 0.5rem;
        text-align: center;
        transition: transform 0.3s ease;
    }
    
    .detail-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #ffffff;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #f8f9fa;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-weight: 600;
        text-shadow: 0 1px 2px rgba(0, 0, 0, 0.2);
    }
    
    .weather-icon {
        animation: float 3s ease-in-out infinite;
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #667eea, #764ba2);
    }
</style>
""",
    unsafe_allow_html=True,
)

st.set_page_config(page_title="Weather App", page_icon="⛅", layout="wide")

# Header
st.markdown(
    """
<div class="main-header">
    <h1>🌤️ Advanced Weather Dashboard</h1>
    <p>Real-time weather information with interactive visualizations</p>
</div>
""",
    unsafe_allow_html=True,
)

# Get location directly from browser
with st.spinner("🌍 Getting your location..."):
    coords = st_javascript("""await new Promise((resolve, reject) => {
        navigator.geolocation.getCurrentPosition(
            (pos) => resolve({lat: pos.coords.latitude, lon: pos.coords.longitude}),
            (err) => reject(err)
        );
    })""")


def get_weather_emoji(condition_id):
    """Get weather emoji based on condition ID"""
    if 200 <= condition_id <= 232:
        return "⛈️"
    elif 300 <= condition_id <= 321:
        return "🌦️"
    elif 500 <= condition_id <= 531:
        return "🌧️"
    elif 600 <= condition_id <= 622:
        return "❄️"
    elif 701 <= condition_id <= 781:
        return "🌫️"
    elif condition_id == 800:
        return "☀️"
    elif 801 <= condition_id <= 804:
        return "⛅"
    else:
        return "🌤️"


def create_temperature_gauge(temp, feels_like):
    """Create a temperature gauge chart"""
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number+delta",
            value=temp,
            domain={"x": [0, 1], "y": [0, 1]},
            title={"text": "Temperature (°C)"},
            delta={"reference": feels_like, "suffix": "°C feels like"},
            gauge={
                "axis": {"range": [-10, 50]},
                "bar": {"color": "#667eea"},
                "steps": [
                    {"range": [-10, 0], "color": "#e3f2fd"},
                    {"range": [0, 15], "color": "#bbdefb"},
                    {"range": [15, 30], "color": "#90caf9"},
                    {"range": [30, 50], "color": "#64b5f6"},
                ],
                "threshold": {
                    "line": {"color": "red", "width": 4},
                    "thickness": 0.75,
                    "value": feels_like,
                },
            },
        )
    )

    fig.update_layout(height=300, margin=dict(l=20, r=20, t=40, b=20))
    return fig


def create_wind_indicator(speed, direction):
    """Create wind direction and speed indicator"""
    fig = go.Figure()

    # Convert wind direction to radians
    angle_rad = direction * 3.14159 / 180

    # Create arrow
    fig.add_trace(
        go.Scatter(
            x=[0, speed * 0.1 * -1 * (angle_rad - 3.14159 / 2)],
            y=[0, speed * 0.1 * -1 * (angle_rad - 3.14159 / 2)],
            mode="lines+markers",
            marker=dict(size=15, symbol="arrow-up", angleref="previous"),
            line=dict(width=5, color="#667eea"),
            showlegend=False,
        )
    )

    fig.update_layout(
        title=f"Wind: {speed} m/s, {direction}°",
        xaxis=dict(range=[-2, 2], showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(range=[-2, 2], showgrid=False, zeroline=False, showticklabels=False),
        height=200,
        margin=dict(l=20, r=20, t=40, b=20),
    )

    return fig


def fetch_weather(lat: float, lon: float):
    params = {"lat": lat, "lon": lon, "appid": API_KEY, "units": "metric"}
    r = requests.get(BASE_URL, params=params)
    r.raise_for_status()
    return r.json()


if coords and isinstance(coords, dict):
    lat, lon = coords["lat"], coords["lon"]

    # Progress bar for loading
    progress_bar = st.progress(0)
    status_text = st.empty()

    for i in range(100):
        progress_bar.progress(i + 1)
        if i < 30:
            status_text.text("🌍 Locating you...")
        elif i < 60:
            status_text.text("🌐 Connecting to weather service...")
        elif i < 90:
            status_text.text("📡 Fetching weather data...")
        else:
            status_text.text("✨ Preparing your weather dashboard...")

    progress_bar.empty()
    status_text.empty()

    try:
        weather = fetch_weather(lat, lon)

        # Extract data
        city = weather.get("name", "Unknown location")
        country = weather.get("sys", {}).get("country", "")
        temp = weather["main"]["temp"]
        feels_like = weather["main"]["feels_like"]
        desc = weather["weather"][0]["description"].capitalize()
        icon_code = weather["weather"][0]["icon"]
        condition_id = weather["weather"][0]["id"]
        icon_url = f"http://openweathermap.org/img/wn/{icon_code}@4x.png"

        humidity = weather["main"]["humidity"]
        pressure = weather["main"]["pressure"]
        wind_speed = weather.get("wind", {}).get("speed", 0)
        wind_deg = weather.get("wind", {}).get("deg", 0)
        visibility = weather.get("visibility", 0) / 1000  # Convert to km
        clouds = weather.get("clouds", {}).get("all", 0)

        # Main weather display
        col1, col2 = st.columns([1, 2])

        with col1:
            st.markdown(
                f"""
            <div class="weather-card">
                <div class="weather-icon">
                    <img src="{icon_url}" width="120">
                </div>
                <h2>{get_weather_emoji(condition_id)} {temp:.1f}°C</h2>
                <p>Feels like {feels_like:.1f}°C</p>
                <h4>{desc}</h4>
                <h3>📍 {city}, {country}</h3>
            </div>
            """,
                unsafe_allow_html=True,
            )

        with col2:
            st.plotly_chart(
                create_temperature_gauge(temp, feels_like), use_container_width=True
            )

        # Detailed weather information
        st.markdown("### 📊 Detailed Weather Information")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown(
                f"""
            <div class="detail-card">
                <div class="metric-value">💧 {humidity}%</div>
                <div class="metric-label">Humidity</div>
            </div>
            """,
                unsafe_allow_html=True,
            )

        with col2:
            st.markdown(
                f"""
            <div class="detail-card">
                <div class="metric-value">🌪️ {pressure} hPa</div>
                <div class="metric-label">Pressure</div>
            </div>
            """,
                unsafe_allow_html=True,
            )

        with col3:
            st.markdown(
                f"""
            <div class="detail-card">
                <div class="metric-value">👁️ {visibility:.1f} km</div>
                <div class="metric-label">Visibility</div>
            </div>
            """,
                unsafe_allow_html=True,
            )

        with col4:
            st.markdown(
                f"""
            <div class="detail-card">
                <div class="metric-value">☁️ {clouds}%</div>
                <div class="metric-label">Cloud Cover</div>
            </div>
            """,
                unsafe_allow_html=True,
            )

        # Wind information
        if wind_speed > 0:
            st.markdown("### 💨 Wind Information")
            col1, col2 = st.columns(2)

            with col1:
                st.plotly_chart(
                    create_wind_indicator(wind_speed, wind_deg),
                    use_container_width=True,
                )

            with col2:
                # Wind speed categories
                if wind_speed < 1:
                    wind_desc = "Calm 😴"
                elif wind_speed < 6:
                    wind_desc = "Light breeze 🍃"
                elif wind_speed < 12:
                    wind_desc = "Moderate breeze 🌿"
                elif wind_speed < 20:
                    wind_desc = "Strong breeze 🌪️"
                else:
                    wind_desc = "High wind ⚠️"

                st.markdown(
                    f"""
                <div class="detail-card" style="margin-top: 2rem;">
                    <h3>{wind_desc}</h3>
                    <p><strong>Speed:</strong> {wind_speed} m/s ({wind_speed * 3.6:.1f} km/h)</p>
                    <p><strong>Direction:</strong> {wind_deg}°</p>
                </div>
                """,
                    unsafe_allow_html=True,
                )

        # Weather comfort index
        st.markdown("### 🏠 Comfort Index")

        # Calculate comfort score (simplified)
        comfort_score = 100
        if temp < 18 or temp > 26:
            comfort_score -= abs(22 - temp) * 5
        if humidity > 60:
            comfort_score -= (humidity - 60) * 0.5
        if wind_speed > 10:
            comfort_score -= (wind_speed - 10) * 3

        comfort_score = max(0, min(100, comfort_score))

        if comfort_score >= 80:
            comfort_emoji = "😊"
            comfort_text = "Excellent"
        elif comfort_score >= 60:
            comfort_emoji = "🙂"
            comfort_text = "Good"
        elif comfort_score >= 40:
            comfort_emoji = "😐"
            comfort_text = "Fair"
        else:
            comfort_emoji = "😷"
            comfort_text = "Poor"

        # Comfort gauge
        fig_comfort = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=comfort_score,
                title={"text": f"Comfort Level {comfort_emoji}"},
                gauge={
                    "axis": {"range": [None, 100]},
                    "bar": {"color": "#667eea"},
                    "steps": [
                        {"range": [0, 25], "color": "#ff6b6b"},
                        {"range": [25, 50], "color": "#feca57"},
                        {"range": [50, 75], "color": "#48dbfb"},
                        {"range": [75, 100], "color": "#0be881"},
                    ],
                },
            )
        )

        fig_comfort.update_layout(height=300, margin=dict(l=20, r=20, t=40, b=20))

        col1, col2 = st.columns([2, 1])
        with col1:
            st.plotly_chart(fig_comfort, use_container_width=True)

        with col2:
            st.markdown(
                f"""
            <div class="detail-card" style="margin-top: 2rem;">
                <h2>{comfort_emoji} {comfort_text}</h2>
                <p><strong>Score:</strong> {comfort_score:.0f}/100</p>
                <hr>
                <p><strong>🌡️ Temperature:</strong> {temp}°C</p>
                <p><strong>💧 Humidity:</strong> {humidity}%</p>
                <p><strong>💨 Wind:</strong> {wind_speed} m/s</p>
            </div>
            """,
                unsafe_allow_html=True,
            )

        # Additional features
        st.markdown("### 🎯 Quick Actions")

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("🔄 Refresh Weather", type="primary"):
                st.experimental_rerun()

        with col2:
            if st.button("📍 Share Location"):
                st.success(
                    f"📍 Current location: {city}, {country} ({lat:.4f}, {lon:.4f})"
                )

        with col3:
            if st.button("📊 Weather Summary"):
                summary = f"""
                **Weather Summary for {city}, {country}**
                - Temperature: {temp}°C (feels like {feels_like}°C)
                - Conditions: {desc}
                - Humidity: {humidity}%
                - Wind: {wind_speed} m/s from {wind_deg}°
                - Comfort Level: {comfort_text} ({comfort_score:.0f}/100)
                """
                st.markdown(summary)

    except requests.exceptions.RequestException as e:
        st.error(
            "🌐 Network error: Could not connect to weather service. Please check your internet connection."
        )
    except KeyError as e:
        st.error("📊 Data error: Weather service returned incomplete data.")
    except Exception as e:
        st.error(f"⚠️ Unexpected error: {str(e)}")

else:
    st.warning("🌍 Please allow location access to get weather data for your area.")
    st.info(
        "💡 **Tip:** Click the location icon in your browser's address bar to enable location access."
    )

# Footer
st.markdown("---")
st.markdown(
    """
<div style="text-align: center; color: #7f8c8d; padding: 2rem;">
    <p>🌤️ Weather data provided by OpenWeatherMap | Built using Streamlit</p>
</div>
""",
    unsafe_allow_html=True,
)
