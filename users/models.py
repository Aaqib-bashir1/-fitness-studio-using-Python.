from django.contrib.auth.models import AbstractUser
from django.db import models

#extended user model for custom user attributes
# This model extends the default Django user model
class CustomUser(AbstractUser):
    email = models.EmailField(unique=True, null=False, blank=False)

    def __str__(self):
        return self.username


