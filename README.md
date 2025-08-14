## OpenWeatherMap API: Current Weather Endpoint

### Request Example

```bash
curl "https://api.openweathermap.org/data/2.5/weather?lat=<lat>&lon=<lon>&appid=<api-key>&units=metric"
```

### Sample Response

```json
{
  "coord": { "lon": 88.4306, "lat": 22.6237 },
  "weather": [
    {
      "id": 804,
      "main": "Clouds",
      "description": "overcast clouds",
      "icon": "04d"
    }
  ],
  "base": "stations",
  "main": {
    "temp": 31.82,
    "feels_like": 37.56,
    "temp_min": 31.82,
    "temp_max": 31.82,
    "pressure": 1002,
    "humidity": 63,
    "sea_level": 1002,
    "grnd_level": 1001
  },
  "visibility": 10000,
  "wind": { "speed": 5.18, "deg": 157, "gust": 6.58 },
  "clouds": { "all": 100 },
  "dt": 1755161116,
  "sys": {
    "country": "IN",
    "sunrise": 1755128569,
    "sunset": 1755175163
  },
  "timezone": 19800,
  "id": 1272243,
  "name": "Dum Dum",
  "cod": 200
}
```
