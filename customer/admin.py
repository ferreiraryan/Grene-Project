from django.contrib import admin

from .models import Customer, Pot, PotGroup, SensorData, Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    # Colunas que aparecem na tabela
    list_display = (
        "title",
        "user",
        "pot",
        "priority",
        "due_date",
        "is_done",
        "is_auto",
        "created_at",
    )
    list_filter = ("priority", "is_done", "is_auto", "due_date")
    search_fields = ("title", "description", "user__username", "pot__name")
    autocomplete_fields = ("user", "pot")

    # Campos de busca (busca por título, dono ou nome do vaso)
    search_fields = (
        "title",
        "description",
        "owner__username",
        "pot__name",
        "group__name",
    )

    # Navegação por data no topo
    # date_hierarchy = "due_at"

    # Ações em massa
    actions = ["mark_as_done", "mark_as_pending"]

    # --- Métodos Personalizados ---

    # Cria uma coluna com ícone de certo/errado baseado no seu método is_overdue
    @admin.display(boolean=True, description="Atrasada?")
    def atrasada_icon(self, obj):
        return obj.is_overdue()

    # Ação para marcar como concluída direto da lista
    @admin.action(description="Marcar selecionadas como Concluídas")
    def mark_as_done(self, request, queryset):
        updated = queryset.update(status="done")
        self.message_user(request, f"{updated} tarefas marcadas como concluídas.")

    # Ação para reabrir tarefas
    @admin.action(description="Marcar selecionadas como Pendentes")
    def mark_as_pending(self, request, queryset):
        queryset.update(status="pending")

    # Organização do formulário de edição (agrupa campos)
    fieldsets = (
        ("Identificação", {"fields": ("title", "description", "owner")}),
        ("Contexto", {"fields": ("pot", "group", "type", "is_auto")}),
        ("Estado", {"fields": ("status", "due_at")}),
    )


@admin.register(PotGroup)
class PotGroupAdmin(admin.ModelAdmin):
    list_display = ("name", "owner")
    search_fields = ("name", "owner__username")
    list_filter = ("owner",)
    # UI aprimorada para selecionar múltiplas plantas
    filter_horizontal = ("pots",)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    # Campos que serão exibidos na lista de customers
    list_display = ("user", "get_username", "get_email")

    # Adiciona um campo de busca
    search_fields = ["user__username", "user__email"]

    # Melhora a visualização de campos com muitos itens (como os favoritos)
    filter_horizontal = ("pots_favoritos",)

    # Métodos para buscar dados do modelo User relacionado
    @admin.display(description="Username")
    def get_username(self, obj):
        return obj.user.username

    @admin.display(description="Email")
    def get_email(self, obj):
        return obj.user.email


@admin.register(Pot)
class PotAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "plant")
    search_fields = ("name", "owner__username", "plant__name")
    list_filter = ("plant",)


@admin.register(SensorData)
class SensorDataAdmin(admin.ModelAdmin):
    list_display = (
        "pot",
        "timestamp",
        "display_temperature",
        "display_humidity",
        "display_soil_moisture",
        "display_light",
    )
    list_filter = ("pot", "timestamp")
    search_fields = ("pot__name",)

    # Método central para buscar dados do JSON de forma segura
    def _get_reading(self, obj, key, default="N/A"):
        if obj.readings_json and isinstance(obj.readings_json, dict):
            return obj.readings_json.get(key, default)
        return default

    @admin.display(description="Temperatura (°C)")
    def display_temperature(self, obj):
        return self._get_reading(obj, "temperature")

    @admin.display(description="Umidade (%)")
    def display_humidity(self, obj):
        return self._get_reading(obj, "humidity")

    @admin.display(description="Umidade do Solo")
    def display_soil_moisture(self, obj):
        return self._get_reading(obj, "soil_moisture")

    @admin.display(description="Luminosidade (lux)")
    def display_light(self, obj):
        return self._get_reading(obj, "light")
