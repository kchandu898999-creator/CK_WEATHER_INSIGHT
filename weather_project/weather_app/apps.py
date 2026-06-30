from django.apps import AppConfig


class WeatherAppConfig(AppConfig):
    name = 'weather_app'

    def ready(self):
        import weather_app.signals
