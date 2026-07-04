import os
import requests
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.db.models import Count, Avg
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from .forms import RegisterForm, UserUpdateForm, ProfileUpdateForm
from .models import WeatherLog, FavoriteCity

API_KEY = os.getenv('OPENWEATHER_API_KEY')


def home(request):
    weather_data = None
    forecast_data = []
    aqi_data = None
    error_message = None
    stats = None

    weather_alert = ""
    ai_insight = ""

    if request.method == "POST":

        city = request.POST.get("city")

        if not city:
            error_message = "Please enter a city name."

        else:
            try:

                # Current Weather API
                url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

                response = requests.get(url, timeout=10)
                response.raise_for_status()

                data = response.json()

                weather_data = {
                    "city": data["name"],
                    "country": data["sys"]["country"],
                    "temperature": data["main"]["temp"],
                    "feels_like": data["main"]["feels_like"],
                    "humidity": data["main"]["humidity"],
                    "pressure": data["main"]["pressure"],
                    "visibility": data["visibility"] / 1000,
                    "wind_speed": data["wind"]["speed"],
                    "description": data["weather"][0]["description"],
                    "icon": data["weather"][0]["icon"],
                    "lat": data["coord"]["lat"],
                    "lon": data["coord"]["lon"],
                }

                temperature = weather_data["temperature"]
                description = weather_data["description"].lower()

                # Weather Alerts
                if temperature >= 40:
                    weather_alert = "⚠️ Extreme Heat Alert"

                elif "rain" in description.lower():
                    weather_alert = "🌧️ Rain Alert"

                elif "storm" in description.lower():
                    weather_alert = "⛈️ Storm Alert"

                elif temperature <= 15:
                    weather_alert = "❄️ Cold Weather Alert"

                else:
                    weather_alert = "✅ No Weather Alerts"

                # AI Insight
                if temperature >= 35:
                    ai_insight = "💡 Carry water and avoid long outdoor activities."

                elif "rain" in description:
                    ai_insight = "💡 Carry an umbrella before going outside."

                elif temperature <= 15:
                    ai_insight = "💡 Wear warm clothes."

                else:
                    ai_insight = "💡 Weather looks pleasant for outdoor activities."

                # Forecast API
                forecast_url = (
                    f"https://api.openweathermap.org/data/2.5/forecast"
                    f"?q={city}&appid={API_KEY}&units=metric"
                )

                forecast_response = requests.get(
                    forecast_url,
                    timeout=10
                )

                forecast_response.raise_for_status()

                forecast_json = forecast_response.json()

                for item in forecast_json["list"][::8][:5]:

                    forecast_data.append({
                        "date": item["dt_txt"],
                        "temp": item["main"]["temp"],
                        "icon": item["weather"][0]["icon"],
                        "description": item["weather"][0]["description"],
                    })

                if forecast_data:

                    temps = [
                        day["temp"]
                        for day in forecast_data
                    ]

                    stats = {
                        "max_temp": max(temps),
                        "min_temp": min(temps),
                        "avg_temp": round(
                            sum(temps) / len(temps),
                            1
                        ),
                    }

                # AQI API
                aqi_url = (
                    f"https://api.openweathermap.org/data/2.5/air_pollution"
                    f"?lat={weather_data['lat']}"
                    f"&lon={weather_data['lon']}"
                    f"&appid={API_KEY}"
                )

                aqi_response = requests.get(
                    aqi_url,
                    timeout=10
                )

                if aqi_response.status_code == 200:

                    aqi_json = aqi_response.json()

                    aqi_value = (
                        aqi_json["list"][0]["main"]["aqi"]
                    )

                    aqi_status_map = {
                        1: "Good 🟢",
                        2: "Fair 🟡",
                        3: "Moderate 🟠",
                        4: "Poor 🔴",
                        5: "Very Poor 🟣",
                    }

                    aqi_data = {
                        "aqi": aqi_value,
                        "status": aqi_status_map.get(
                            aqi_value,
                            "Unknown"
                        ),
                    }

                # Save History
                if request.user.is_authenticated:

                    WeatherLog.objects.create(
                        user=request.user,
                        city=weather_data["city"],
                        country=weather_data["country"],
                        temperature=weather_data["temperature"],
                        feels_like=weather_data["feels_like"],
                        humidity=weather_data["humidity"],
                        pressure=weather_data["pressure"],
                        visibility=weather_data["visibility"],
                        wind_speed=weather_data["wind_speed"],
                        description=weather_data["description"],
                        icon=weather_data["icon"],
                    )

            except requests.exceptions.RequestException:
                error_message = (
                    "Could not fetch weather data. "
                    "Please try again later."
                )

            except (KeyError, IndexError):
                error_message = (
                    "City not found. "
                    "Please check the city name."
                )

    context = {
        "weather_data": weather_data,
        "forecast_data": forecast_data,
        "aqi_data": aqi_data,
        "stats": stats,
        "weather_alert": weather_alert,
        "ai_insight": ai_insight,
        "error_message": error_message,
    }

    return render(
        request,
        "home.html",
        context
    )


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()

            username = form.cleaned_data["username"]
            password = form.cleaned_data["password1"]

            user = authenticate(
                request,
                username=username,
                password=password
            )

            if user is not None:
                login(request, user)

            messages.success(request, "Registration successful.")
            return redirect("home")
        else:
            messages.error(
                request,
                "Registration failed. Please correct the errors below."
            )
    else:
        form = RegisterForm()

    return render(request, "register.html", {"form": form})

@login_required
def history(request):
    logs = WeatherLog.objects.filter(user=request.user)
    total_searches = logs.count()
    city_stats = logs.values('city').annotate(count=Count('city')).order_by('-count')[:6]
    most_searched_city = city_stats.first() if city_stats else None
    average_temp = None
    if logs:
        avg = logs.aggregate(avg_temp=Avg('temperature'))['avg_temp']
        if avg is not None:
            average_temp = round(avg, 1)
    
    return render(request, 'history.html', {
        'logs': logs,
        'total_searches': total_searches,
        'city_stats': city_stats,
        'most_searched_city': most_searched_city,
        'average_temp': average_temp
    })


@login_required
def add_favorite(request, city):
    FavoriteCity.objects.get_or_create(user=request.user, city=city)
    messages.success(request, f'{city} added to favorites.')
    return redirect('favorites')


@login_required
def favorites(request):
    favs = FavoriteCity.objects.filter(user=request.user)
    popular = (
        FavoriteCity.objects.values('city')
        .annotate(count=Count('id'))
        .order_by('-count')[:5]
    )
    return render(request, 'favorites.html', {'favs': favs, 'popular': popular})


@login_required
def download_report(request):
    logs = WeatherLog.objects.filter(user=request.user)[:50]
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="weather_report.pdf"'
    p = canvas.Canvas(response)
    y = 800
    p.setFont('Helvetica-Bold', 14)
    p.drawString(50, y, f"Weather Report for {request.user.username}")
    y -= 30
    p.setFont('Helvetica', 10)
    for log in logs:
        line = f"{log.created_at.strftime('%Y-%m-%d %H:%M')} - {log.city}, {log.country}: {log.temperature}°C, {log.description}"
        p.drawString(50, y, line)
        y -= 15
        if y < 50:
            p.showPage()
            y = 800
    p.showPage()
    p.save()
    return response


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def profile(request):
    return render(request, "profile.html")


@login_required
def edit_profile(request):
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=request.user.profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form
    }
    return render(request, 'edit_profile.html', context)


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was successfully updated!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'change_password.html', {'form': form})


def about(request):
    return render(request, 'about.html')


def contact(request):
    if request.method == 'POST':
        messages.success(request, 'Your message has been sent successfully!')
        return redirect('contact')
    return render(request, 'contact.html')