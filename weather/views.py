from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from datetime import datetime, timezone

from django.shortcuts import render, redirect
import requests
from datetime import datetime

from django.conf import settings
from .models import WeatherSearch, FavoriteCity


@login_required
def home(request):
    weather_data = None
    forecast_data = []
    error = None
    forecast_error = None
    weather_tip = None
    weather_alert= None
    recent_searches = WeatherSearch.objects.filter(
    user=request.user
    ).order_by('-searched_at')[:5]

    city = request.GET.get('city', '').strip()

    latitude = request.GET.get('lat')
    longitude = request.GET.get('lon')
    if not city and not (latitude and longitude):
        error = "Please enter a city name or use your current location."
    elif not settings.OPENWEATHER_API_KEY:
        error = "Weather API key is not configured."
    else:
        base_url = "https://api.openweathermap.org/data/2.5/"
        params = {
        'appid': settings.OPENWEATHER_API_KEY,
        'units': 'metric'
        }
        if latitude and longitude:
            params['lat'] = latitude
            params['lon'] = longitude
        else:
            params['q'] = city

        try:
            # Current weather
            response = requests.get(
                base_url + "weather",
                params=params,
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()

                feels_like = data['main']['feels_like']
                pressure = data['main']['pressure']
                visibility = data.get('visibility', 0) / 1000
                wind_direction = data.get('wind', {}).get('deg', 'N/A')

                sunrise = datetime.fromtimestamp(
                    data['sys']['sunrise'], timezone.utc
                )
                sunset = datetime.fromtimestamp(
                    data['sys']['sunset'], timezone.utc
                )

                weather_data = {
                    'city': data['name'],
                    'country': data['sys']['country'],
                    'temperature': data['main']['temp'],
                    'humidity': data['main']['humidity'],
                    'wind_speed': data['wind']['speed'],
                    'description': data['weather'][0]['description'].title(),
                    'icon': data['weather'][0]['icon'],
                    'feels_like': feels_like,
                    'pressure': pressure,
                    'visibility': visibility,
                    'wind_direction': wind_direction,
                    'sunrise': sunrise,
                    'sunset': sunset,
                }

                weather_alert = None
                if weather_data:
                    temperature = weather_data['temperature']
                    description = weather_data['description'].lower()
                    wind_speed = weather_data['wind_speed']

                    if temperature >= 40:
                        weather_alert = "Extreme heat alert! Avoid direct sunlight and drink plenty of water."

                    elif 'thunderstorm' in description:
                        weather_alert = "Thunderstorm alert! Stay indoors and avoid outdoor activities."

                    elif 'rain' in description:
                        weather_alert = "Rain alert! Carry an umbrella when going outside."

                    elif temperature <= 10:
                        weather_alert = "Cold weather alert! Wear warm clothes."

                    elif wind_speed >= 10:
                        weather_alert = "Strong wind alert! Be careful when travelling outdoors."
                # Weather recommendations
                temperature = weather_data['temperature']
                description = weather_data['description'].lower()
                if 'thunderstorm' in description:
                    weather_tip = "Stay indoors and avoid outdoor activities during thunderstorms."
                elif 'rain' in description or 'drizzle' in description:
                    weather_tip = "Carry an umbrella or raincoat when going outside."
                elif 'snow' in description:
                    weather_tip = "Wear warm clothes and be careful on slippery roads."
                elif temperature >= 35:
                    weather_tip = "It is very hot! Drink plenty of water and avoid direct sunlight."
                elif temperature <= 10:
                    weather_tip = "It is very cold! Wear warm clothes when going outside."
                elif 'clear' in description:
                    weather_tip = "Enjoy the clear weather! Stay hydrated and protect yourself from sunlight."
                else:
                    weather_tip = "Have a great day! Check the forecast before planning outdoor activities."

                # Save search history
                WeatherSearch.objects.create(
                    user=request.user,
                    city=weather_data['city'],
                    temperature=weather_data['temperature'],
                    humidity=weather_data['humidity'],
                    wind_speed=weather_data['wind_speed'],
                    description=weather_data['description']
                )

                # Five-day forecast
                try:
                    forecast_response = requests.get(
                        base_url + "forecast",
                        params=params,
                        timeout=10
                    )

                    if forecast_response.status_code == 200:
                        forecast_json = forecast_response.json()
                        daily_data = {}

                        for item in forecast_json['list']:
                            date_key = item['dt_txt'][:10]

                            if date_key not in daily_data:
                                daily_data[date_key] = []

                            daily_data[date_key].append(item)

                        for date_key, readings in sorted(daily_data.items())[:5]:
                            temperatures = [
                                reading['main']['temp']
                                for reading in readings
                            ]

                            representative = min(
                                readings,
                                key=lambda reading: abs(
                                    datetime.strptime(
                                        reading['dt_txt'],
                                        '%Y-%m-%d %H:%M:%S'
                                    ).hour - 12
                                )
                            )

                            forecast_data.append({
                                'date': datetime.strptime(
                                    date_key, '%Y-%m-%d'
                                ).strftime('%a, %d %b'),
                                'average': round(
                                    sum(temperatures) / len(temperatures), 1
                                ),
                                'minimum': round(min(temperatures), 1),
                                'maximum': round(max(temperatures), 1),
                                'description': representative['weather'][0]['description'].title(),
                                'icon': representative['weather'][0]['icon'],
                            })

                    else:
                        forecast_error = "Unable to retrieve the 5-day forecast."

                except (requests.exceptions.RequestException, ValueError):
                    forecast_error = "Forecast service is temporarily unavailable."

            elif response.status_code == 404:
                error = "City not found. Please enter a valid city name."

            elif response.status_code == 401:
                error = "Invalid API key. Please check your OpenWeather API configuration."

            elif response.status_code == 429:
                error = "API request limit reached. Please try again later."

            else:
                error = "Weather service is temporarily unavailable. Please try again."

        except requests.exceptions.Timeout:
            error = "Weather service took too long to respond. Please try again."

        except requests.exceptions.ConnectionError:
            error = "Unable to connect to the weather service. Check your internet connection."

        except requests.exceptions.RequestException:
            error = "A network error occurred. Please try again."

        except (ValueError, KeyError, TypeError):
            error = "Unable to process weather information. Please try again."

    return render(request, 'weather/home.html', {
        'weather_data': weather_data,
        'forecast_data': forecast_data,
        'error': error,
        'forecast_error': forecast_error,
        'weather_tip': weather_tip,
        'recent_searches': recent_searches,
        'weather_alert': weather_alert,
    })


def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'weather/register.html', {
        'form': form
    })

@login_required
def search_history(request):
    history = WeatherSearch.objects.filter(
        user=request.user
    ).order_by('-searched_at')

    return render(request, 'weather/history.html', {
        'history': history
    })

@login_required
def delete_history(request, id):
    if request.method == 'POST':
        record = WeatherSearch.objects.get(
            id=id,
            user=request.user
        )
        record.delete()

    return redirect('history')

@login_required
def clear_history(request):
    if request.method == 'POST':
        WeatherSearch.objects.filter(
            user=request.user
        ).delete()

    return redirect('history')

@login_required
def dashboard(request):
    history = WeatherSearch.objects.filter(user=request.user)

    total_searches = history.count()

    recent_searches = history.order_by('-searched_at')[:5]

    highest_temperature = history.order_by(
        '-temperature'
    ).first()

    if total_searches > 0:
        average_temperature = sum(
            float(item.temperature) for item in history
        ) / total_searches
    else:
        average_temperature = 0

    context = {
        'total_searches': total_searches,
        'recent_searches': recent_searches,
        'highest_temperature': highest_temperature,
        'average_temperature': round(average_temperature, 2),
    }

    return render(request, 'weather/dashboard.html', context)

@login_required
def favorites(request):
    favorite_cities = FavoriteCity.objects.filter(user=request.user)

    return render(request, 'weather/favorites.html', {
        'favorite_cities': favorite_cities
    })


@login_required
def add_favorite(request):
    if request.method == 'POST':
        city_name = request.POST.get('city_name', '').strip()

        if city_name:
            FavoriteCity.objects.get_or_create(
                user=request.user,
                city_name=city_name
            )

    return redirect('favorites')


@login_required
def remove_favorite(request, favorite_id):
    if request.method == 'POST':
        FavoriteCity.objects.filter(
            id=favorite_id,
            user=request.user
        ).delete()

    return redirect('favorites')


@login_required
def compare_weather(request):
    city1_data = None
    city2_data = None
    warmer_city = None
    temperature_difference = None
    error = None

    city1 = request.GET.get('city1', '').strip()
    city2 = request.GET.get('city2', '').strip()

    if city1 and city2:
        api_key = settings.OPENWEATHER_API_KEY

        def get_weather(city):
            url = "https://api.openweathermap.org/data/2.5/weather"

            params = {
                'q': city,
                'appid': api_key,
                'units': 'metric'
            }

            response = requests.get(url, params=params, timeout=10)

            print("City:", city)
            print("Status Code:", response.status_code)
            print("API Response:", response.text)

            if response.status_code == 200:
                data = response.json()

                return {
                    'city': data['name'],
                    'temperature': round(data['main']['temp'], 1),
                    'description': data['weather'][0]['description'].title(),
                    'humidity': data['main']['humidity'],
                    'wind_speed': data['wind']['speed']
                }

            return None

        try:
            city1_data = get_weather(city1)
            city2_data = get_weather(city2)

            if not city1_data or not city2_data:
                error = "One or both city names are invalid. Please try again."
            else:
                temp1 = city1_data['temperature']
                temp2 = city2_data['temperature']

                temperature_difference = round(abs(temp1 - temp2), 1)

                if temp1 > temp2:
                    warmer_city = city1_data['city']
                elif temp2 > temp1:
                    warmer_city = city2_data['city']
                else:
                    warmer_city = "Both cities have the same temperature"

        except requests.exceptions.RequestException:
            error = "Unable to connect to the weather service. Please try again."

    return render(request, 'weather/compare.html', {
        'city1_data': city1_data,
        'city2_data': city2_data,
        'error': error,
        'warmer_city': warmer_city,
        'temperature_difference': temperature_difference
    })
