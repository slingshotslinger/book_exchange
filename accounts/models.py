from django.contrib.auth.models import User
from django.db import models

from .validators import validate_avatar_image


class UserProfile(models.Model):
    """Resident profile with validated avatar for the Community Book Exchange Hub."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        validators=[validate_avatar_image],
    )
    room_number = models.CharField(max_length=50, blank=True, help_text='e.g., Block B - 204')
    bio = models.TextField(max_length=400, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.user.username} Profile'
