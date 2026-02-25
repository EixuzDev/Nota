from django.db import models
from django.contrib.auth.models import AbstractUser, UserManager

# Create your models here.

class CustomUserManager(UserManager):
    def create_superuser(self, username, email, password):
        user = self.create_user(
            username=username,
            email=email,
            password=password,
            role='admin'
        )

        user.is_staff = True
        user.is_superuser=True
        user.save()
        return user
    
class User(AbstractUser):
    ROLE_CHOICES = [
        ('user','Usuario')
    ]

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    objects = CustomUserManager()


class Notas(models.Model):
    titulo = models.CharField(max_length=50)
    contenido = models.TextField(blank=True, null=True)
    fecha = models.DateField(auto_now_add=True)
    favorito = models.BooleanField(default=False)
