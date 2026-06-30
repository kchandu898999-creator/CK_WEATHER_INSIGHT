from django.conf import settings
from django.db import models
from django.contrib.auth.models import User
from PIL import Image


class WeatherLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=10)
    temperature = models.FloatField()
    feels_like = models.FloatField()
    humidity = models.IntegerField()
    pressure = models.IntegerField()
    visibility = models.FloatField()
    wind_speed = models.FloatField()
    description = models.CharField(max_length=200)
    icon = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"{self.city} - {self.created_at.strftime('%Y-%m-%d %H:%M:%S')}"


class UserPreference(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences')
    default_city = models.CharField(max_length=100, blank=True, null=True)
    temperature_unit = models.CharField(max_length=10, default='metric', choices=[('metric', 'Celsius'), ('imperial', 'Fahrenheit')])
    theme = models.CharField(max_length=20, default='default', choices=[('default', 'Default'), ('dark', 'Dark')])
    notifications_enabled = models.BooleanField(default=False)

    def __str__(self):
        return f"Preferences for {self.user.username}"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='profile_pics', default='default-user.png', blank=True, null=True)
    bio = models.TextField(max_length=500, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

    @property
    def avatar_url(self):
        if self.avatar and self.avatar.name:
            try:
                if self.avatar.storage.exists(self.avatar.name):
                    return self.avatar.url
            except Exception:
                pass
        return f"{settings.STATIC_URL.rstrip('/')}/images/default-user.png"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.avatar:
            try:
                img = Image.open(self.avatar.path)
                if img.height > 300 or img.width > 300:
                    output_size = (300, 300)
                    img.thumbnail(output_size)
                    img.save(self.avatar.path)
            except Exception:
                pass


class FavoriteCity(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    city = models.CharField(max_length=100)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.city