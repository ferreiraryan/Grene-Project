import uuid

from django import forms
from django.contrib.auth import authenticate, password_validation
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.text import slugify

# customer/forms.py
from plantCatalogue.models import Plant

# customer/forms.py
from .models import Pot, PotGroup, Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = [
            "pot",
            "title",
            "description",
            "priority",  # <--- ADICIONADO
            "due_date",  # <--- ADICIONADO
        ]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "placeholder": "Ex.: Regar Manjericão",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Detalhes rápidos da tarefa (opcional)...",
                }
            ),
            # Opcional: garante que o input padrão seja do tipo date
            "due_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, user=None, pot=None, **kwargs):
        """
        - user: usado pra limitar os vasos ao dono.
        - pot: se vier, já deixa o campo pot pré-selecionado.
        """
        super().__init__(*args, **kwargs)

        if user is not None:
            self.fields["pot"].queryset = Pot.objects.filter(owner=user)

        # se vier um pot específico, trava o campo pra esse vaso
        if pot is not None:
            self.fields["pot"].initial = pot


class PotGroupForm(forms.ModelForm):
    pots = forms.ModelMultipleChoiceField(
        queryset=Pot.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Vasos deste grupo",
    )

    class Meta:
        model = PotGroup
        fields = ["name", "description", "pots"]

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user")
        super().__init__(*args, **kwargs)
        self.fields["pots"].queryset = Pot.objects.filter(owner=user).order_by("name")


class PotCreateForm(forms.ModelForm):
    class Meta:
        model = Pot
        fields = ["name", "plant"]
        widgets = {"plant": forms.HiddenInput()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["plant"].queryset = Plant.objects.all()
        self.fields["name"].widget.attrs.update(
            {
                "class": "w-full border border-gray-300 rounded-lg px-3 py-2 focus:ring-2 focus:ring-grene-accent focus:border-grene-accent",
                "placeholder": "Apelido do vaso",
            }
        )

    def save(self, user, commit=True):
        pot = super().save(commit=False)
        pot.owner = user
        # gera slug a partir do nome e uuid curto para garantir unicidade
        base = slugify(pot.name) or "pot"
        pot.slug = f"{base}-{uuid.uuid4().hex[:6]}"
        if commit:
            pot.save()
        return pot


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(
        required=True,
        min_length=3,
    )
    last_name = forms.CharField(
        required=True,
        min_length=3,
    )
    password1 = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        help_text=password_validation.password_validators_help_text_html(),
        required=True,
    )

    password2 = forms.CharField(
        label="Password 2",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        help_text="Use the same password as before.",
        required=True,
    )
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data["first_name"]
        user.email = self.cleaned_data["email"]

        if commit:
            user.save()

        return user

    def clean_email(self):
        email = self.cleaned_data.get("email")

        if User.objects.filter(email=email).exists():
            self.add_error(
                "email", ValidationError("Ja existe esse email.", code="invalid")
            )

        return email


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Nome ou Email", widget=forms.TextInput(attrs={"autofocus": True})
    )

    def clean(self):
        username_or_email = self.cleaned_data.get("username")
        password = self.cleaned_data.get("password")

        if username_or_email and password:
            # Primeiro tenta autenticar com o username
            user = authenticate(
                self.request, username=username_or_email, password=password
            )

            if user is None:
                # Se não achou, tenta pelo email
                try:
                    user_obj = User.objects.get(email=username_or_email)
                    user = authenticate(
                        self.request, username=user_obj.username, password=password
                    )
                except User.DoesNotExist:
                    user = None  # Importante garantir isso

            if user is None:
                raise ValidationError("Usuário ou senha inválidos.")

            # Só chama confirm_login_allowed se user for válido
            self.confirm_login_allowed(user)

            # Salva o user autenticado no form (pra login_view usar depois)
            self.user_cache = user

        return self.cleaned_data
