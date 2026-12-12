from django.db import models
from django.contrib.auth.models import User


class WeatherSearch(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    city = models.CharField(max_length=100)
    temperature = models.DecimalField(max_digits=6, decimal_places=2)
    humidity = models.PositiveIntegerField()
    wind_speed = models.DecimalField(max_digits=6, decimal_places=2)
    description = models.CharField(max_length=200)
    searched_at = models.DateTimeField(auto_now_add=True)


from django.db import models
from django.contrib.auth.models import User


class FavoriteCity(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='favorite_cities'
    )

    city_name = models.CharField(max_length=100)

    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'city_name')

    def __str__(self):
        return f"{self.city_name} - {self.user.username}"


    def __str__(self):
        return self.city