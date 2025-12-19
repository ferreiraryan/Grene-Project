import secrets

from django.conf import settings
from django.contrib.auth.models import User
from django.db import models
from django.db.utils import IntegrityError
from django.utils.text import slugify
from django.utils import timezone

# É importante importar de outros apps no início do arquivo
from plantCatalogue.models import Plant


def generate_api_key():
    return secrets.token_hex(32)


# MODELO 'POT' MOVIDO PARA CIMA
# para que o modelo 'Customer' possa encontrá-lo
class Pot(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    plant = models.ForeignKey(Plant, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    slug = models.SlugField(
        max_length=255, unique=True, blank=True
    )  # unique=True é recomendado para slugs
    api_key = models.CharField(max_length=64, unique=True, default=generate_api_key)

    class Meta:
        # A lista 'constraints' é a forma moderna e substitui 'unique_together'
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "name"],
                name="unique_pot_name_per_owner",
            ),
            models.UniqueConstraint(
                fields=["owner", "slug"], name="unique_pot_slug_per_owner"
            ),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)

        # Lógica de slug único refatorada para ser mais eficiente e segura
        # Evita múltiplos acessos ao DB dentro de um loop try/except
        queryset = Pot.objects.filter(owner=self.owner, slug=self.slug)
        if self.pk:  # Se for uma atualização, exclui o próprio objeto da verificação
            queryset = queryset.exclude(pk=self.pk)

        if queryset.exists():
            # Se o slug já existe, gera um novo com um sufixo numérico
            original_slug = self.slug
            counter = 1
            while Pot.objects.filter(owner=self.owner, slug=self.slug).exists():
                self.slug = f"{original_slug}-{counter}"
                counter += 1

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.owner.username})"


class PotGroup(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pot_groups"
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    pots = models.ManyToManyField(Pot, related_name="pots_of_group", blank=True)

    class Meta:
        # Garante que um usuário não possa ter dois grupos com o mesmo nome
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "name"], name="unique_pot_group_per_owner"
            )
        ]

    def __str__(self):
        return f"{self.name} (de {self.owner.username})"


class Customer(models.Model):
    # Ligação um-para-um com o usuário padrão do Django
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    # Relacionamento com os 'Pots' favoritos
    # Agora funciona, pois o modelo Pot já foi definido acima
    pots_favoritos = models.ManyToManyField(
        Pot, related_name="favoritado_por", blank=True
    )

    def __str__(self):
        return self.user.username


class SensorData(models.Model):
    pot = models.ForeignKey(Pot, on_delete=models.CASCADE, related_name="sensor_data")
    timestamp = models.DateTimeField(auto_now_add=True)

    readings_json = models.JSONField()

    def __str__(self):
        return f"Data for {self.pot.name} at {self.timestamp}"

    # O código comentado abaixo não é necessário.
    # O Django JSONField já retorna um dicionário Python automaticamente.
    # Você pode simplesmente acessar `instancia_de_sensordata.readings_json`.


class Task(models.Model):
    PRIORITY_CHOICES = [
        ("low", "Baixa"),
        ("normal", "Normal"),
        ("high", "Alta"),
    ]

    user = models.ForeignKey(
        "auth.User", on_delete=models.CASCADE, related_name="tasks"
    )
    pot = models.ForeignKey(
        "customer.Pot",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="tasks",
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    is_done = models.BooleanField(default=False)
    is_auto = models.BooleanField(default=False)

    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default="normal",
    )
    due_date = models.DateField(null=True, blank=True)

    source = models.CharField(max_length=50, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def is_overdue(self):
        return (
            self.due_date is not None
            and self.due_date < timezone.localdate()
            and not self.is_done
        )

    @property
    def is_due_today(self):
        return self.due_date is not None and self.due_date == timezone.localdate()

    def __str__(self):
        return f"{self.title} ({self.user.username})"
