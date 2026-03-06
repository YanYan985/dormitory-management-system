from django.db import models
from django.utils import timezone


class Room(models.Model):
    STATUS_CHOICES = [
        ('available', 'Còn trống'),
        ('full', 'Đầy'),
        ('maintenance', 'Đang bảo trì'),
    ]

    room_number = models.CharField(max_length=20, unique=True)
    building = models.CharField(max_length=50)
    capacity = models.PositiveIntegerField()
    current_occupancy = models.PositiveIntegerField(default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    room_image = models.ImageField(upload_to='rooms/', null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['price']

    def __str__(self) -> str:
        return f'{self.building} - {self.room_number}'
