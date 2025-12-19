# customers/signals.py

from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Customer


@receiver(post_save, sender=User)
def criar_ou_atualizar_customer(sender, instance, created, **kwargs):
    """
    Cria um perfil Customer para cada novo User.
    """
    if created:
        Customer.objects.create(user=instance)
