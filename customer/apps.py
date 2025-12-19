from django.apps import AppConfig


class CustomerConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "customer"

    def ready(self):
        # Importa os sinais para que eles sejam registrados
        import customer.signals
