from django.contrib import admin
from .models import WeatherLog, UserPreference, UserProfile, FavoriteCity


@admin.register(WeatherLog)
class WeatherLogAdmin(admin.ModelAdmin):
    list_display = ['city', 'country', 'temperature', 'user', 'created_at']
    list_filter = ['country', 'created_at', 'user']
    search_fields = ['city', 'user__username']
    readonly_fields = ['created_at']


@admin.register(UserPreference)
class UserPreferenceAdmin(admin.ModelAdmin):
    list_display = ['user', 'default_city', 'temperature_unit', 'theme']
    list_filter = ['temperature_unit', 'theme']
    search_fields = ['user__username', 'default_city']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at', 'updated_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['user__username']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(FavoriteCity)
class FavoriteCityAdmin(admin.ModelAdmin):
    list_display = ['user', 'city', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'city']
    readonly_fields = ['created_at']

