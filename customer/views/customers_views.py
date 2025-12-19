# customer/views.py
from django.views.decorators.http import require_POST
from customer.demo_utils import (
    customer_or_demo_required,
    demo_block_writes,
    get_active_user,
)


from datetime import timedelta
from statistics import mean

from django.contrib import auth, messages
from django.db.models import Case, IntegerField, Prefetch, Q, When
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET
from django.views.generic.detail import DetailView

from customer.form import PotCreateForm, PotGroupForm, RegisterForm, LoginForm, TaskForm
from customer.models import Customer, Pot, PotGroup, SensorData, Task
from plantCatalogue.models import Plant

# ✅ demo helpers
from customer.demo_utils import (
    customer_or_demo_required,
    demo_block_writes,
    get_active_user,
    is_demo,
)
from customer.mixins import CustomerOrDemoRequiredMixin


# ---------------------------
# DEMO ENTER / EXIT
# ---------------------------


def demo_enter(request):
    request.session["is_demo"] = True
    request.session["demo_customer_slug"] = "demo"  # opcional (se quiser usar depois)
    return redirect("customer:index")


def demo_exit(request):
    request.session.pop("is_demo", None)
    request.session.pop("demo_customer_slug", None)
    return redirect("customer:login")


# ---------------------------
# TASKS
# ---------------------------
@require_POST
@customer_or_demo_required
def create_task_from_health_action(request, pot_slug):
    blocked = demo_block_writes(request)
    if blocked:
        return blocked

    active_user = get_active_user(request)
    pot = get_object_or_404(Pot, owner=active_user, slug=pot_slug)

    action_key = request.POST.get("action_key")
    if not action_key:
        messages.error(request, "Ação inválida.")
        return redirect("customer:pot_detail", pot_slug=pot.slug)

    # recalcula health e pega ações "de verdade"
    # (reaproveitando a lógica do PotDetailView)
    view = PotDetailView()
    view.request = request
    view.object = pot
    health = view._compute_health()

    actions = health.get("actions") or []
    action = next((a for a in actions if a.get("key") == action_key), None)
    if not action:
        messages.error(request, "Essa ação não está mais disponível.")
        return redirect("customer:pot_detail", pot_slug=pot.slug)

    level = action.get("level")
    priority = (
        "high" if level == "critical" else ("normal" if level == "warning" else "low")
    )

    # due_date sugerida
    today = timezone.localdate()
    due_date = (
        today if level in ("critical", "warning") else (today + timedelta(days=1))
    )

    Task.objects.create(
        user=active_user,
        pot=pot,
        title=action["title"],
        description=action["message"],
        priority=priority,
        due_date=due_date,
        is_auto=True,  # 💡 marca como “gerada pelo sistema”
        is_done=False,
        source="health_insight",  # 💡 rastreável
    )

    messages.success(request, "Tarefa criada a partir do diagnóstico.")
    return redirect("customer:pot_detail", pot_slug=pot.slug)


@customer_or_demo_required
def task_dismiss(request, task_id):
    blocked = demo_block_writes(request)
    if blocked:
        return blocked

    active_user = get_active_user(request)
    task = get_object_or_404(Task, id=task_id, user=active_user)
    task.delete()
    return redirect(request.META.get("HTTP_REFERER", "customer:task_list"))


@customer_or_demo_required
def task_toggle_status(request, pk):
    blocked = demo_block_writes(request)
    if blocked:
        return blocked

    active_user = get_active_user(request)
    task = get_object_or_404(Task, pk=pk, user=active_user)
    task.is_done = not task.is_done
    task.save()

    next_url = request.GET.get("next")
    if next_url:
        return redirect(next_url)
    return redirect("customer:task_list")


@customer_or_demo_required
def task_list(request):
    active_user = get_active_user(request)
    tasks = Task.objects.filter(user=active_user).select_related("pot")

    manual_tasks = tasks.filter(is_auto=False).order_by(
        "is_done", "due_date", "-created_at"
    )
    auto_tasks = tasks.filter(is_auto=True).order_by(
        "is_done", "due_date", "-created_at"
    )

    context = {
        "manual_tasks": manual_tasks,
        "auto_tasks": auto_tasks,
        "is_demo": is_demo(request),
    }
    return render(request, "customer/task_list.html", context)


@customer_or_demo_required
def task_create(request):
    blocked = demo_block_writes(request)
    if blocked:
        return blocked

    active_user = get_active_user(request)

    if request.method == "POST":
        form = TaskForm(request.POST, user=active_user)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = active_user
            task.is_auto = False
            task.is_done = False
            task.save()
            return redirect("customer:task_list")
    else:
        form = TaskForm(user=active_user)

    return render(request, "customer/task_form.html", {"form": form, "mode": "create"})


@customer_or_demo_required
def task_toggle_done(request, pk):
    blocked = demo_block_writes(request)
    if blocked:
        return blocked

    active_user = get_active_user(request)
    task = get_object_or_404(Task, pk=pk, user=active_user)
    task.is_done = not task.is_done
    task.save()
    return redirect("customer:task_list")


@customer_or_demo_required
def task_delete(request, pk):
    blocked = demo_block_writes(request)
    if blocked:
        return blocked

    active_user = get_active_user(request)
    task = get_object_or_404(Task, pk=pk, user=active_user)
    task.delete()
    return redirect("customer:task_list")


@customer_or_demo_required
def task_detail(request, pk):
    active_user = get_active_user(request)
    task = get_object_or_404(Task, pk=pk, user=active_user)
    return render(
        request,
        "customer/task_detail.html",
        {"task": task, "is_demo": is_demo(request)},
    )


@customer_or_demo_required
def task_create_for_pot(request, pot_slug):
    blocked = demo_block_writes(request)
    if blocked:
        return blocked

    active_user = get_active_user(request)
    pot = get_object_or_404(Pot, owner=active_user, slug=pot_slug)

    if request.method == "POST":
        form = TaskForm(request.POST, user=active_user)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = active_user
            task.pot = pot
            task.is_auto = False
            task.is_done = False
            task.save()
            return redirect("customer:pot_detail", pot_slug=pot.slug)
    else:
        form = TaskForm(user=active_user, initial={"pot": pot})

    return render(
        request,
        "customer/task_form.html",
        {"form": form, "mode": "create", "pot": pot, "is_demo": is_demo(request)},
    )


# ---------------------------
# SENSOR HISTORY HELPERS
# ---------------------------


def _get_range_days(param: str) -> int:
    mapping = {"7d": 7, "30d": 30, "90d": 90}
    return mapping.get(param, 7)


# ---------------------------
# API / HISTORY
# ---------------------------


@customer_or_demo_required
def pot_history_api(request, pot_slug):
    active_user = get_active_user(request)
    pot = get_object_or_404(Pot, slug=pot_slug, owner=active_user)

    range_param = request.GET.get("range", "7d")
    days = _get_range_days(range_param)
    window_start = timezone.now() - timedelta(days=days)

    qs = SensorData.objects.filter(pot=pot, timestamp__gte=window_start).order_by(
        "timestamp"
    )

    history = []
    for s in qs:
        r = s.readings_json or {}

        temp = r.get("temperature")
        if temp is None:
            temp = r.get("temperature_air")

        hum = r.get("humidity")
        if hum is None:
            hum = r.get("humidity_air")

        history.append(
            {
                "timestamp": s.timestamp.isoformat(),
                "temperature": temp,
                "humidity": hum,
                "soil_moisture": r.get("soil_moisture"),
                "light": r.get("light"),
            }
        )

    return JsonResponse({"history": history})


@customer_or_demo_required
def pot_latest_data(request, pot_slug):
    active_user = get_active_user(request)
    pot = get_object_or_404(Pot, slug=pot_slug, owner=active_user)

    try:
        latest = SensorData.objects.filter(pot=pot).latest("timestamp")
        data = latest.readings_json or {}
    except SensorData.DoesNotExist:
        data = {"temperature": None, "humidity": None, "light": None}

    return JsonResponse(data)


@customer_or_demo_required
def pot_historical_data(request, pot_slug):
    active_user = get_active_user(request)
    pot = get_object_or_404(Pot, slug=pot_slug, owner=active_user)

    sensor_entries = SensorData.objects.filter(pot=pot).order_by("-timestamp")[:50]
    history = []

    for entry in reversed(sensor_entries):
        readings = entry.readings_json or {}
        history.append(
            {
                "timestamp": entry.timestamp.isoformat(),
                "temperature": readings.get("temperature"),
                "humidity": readings.get("humidity"),
                "soil_moisture": readings.get("soil_moisture"),
                "light": readings.get("light"),
            }
        )

    return JsonResponse({"pot": pot.name, "history": history})


@customer_or_demo_required
def pot_history_page(request, pot_slug):
    active_user = get_active_user(request)
    pot = get_object_or_404(Pot, slug=pot_slug, owner=active_user)

    range_param = request.GET.get("range", "7d")
    days = _get_range_days(range_param)
    window_start = timezone.now() - timedelta(days=days)

    qs = SensorData.objects.filter(pot=pot, timestamp__gte=window_start).order_by(
        "timestamp"
    )
    readings = [s.readings_json or {} for s in qs]

    def extract_list(key, alt_key=None):
        vals = []
        for r in readings:
            v = r.get(key)
            if v is None and alt_key:
                v = r.get(alt_key)
            if v is not None:
                vals.append(v)
        return vals

    temps = extract_list("temperature", "temperature_air")
    hums = extract_list("humidity", "humidity_air")
    soils = extract_list("soil_moisture")
    lights = extract_list("light")

    def build_summary(values):
        if not values:
            return {"avg": None, "min": None, "max": None}
        return {
            "avg": round(mean(values), 1),
            "min": round(min(values), 1),
            "max": round(max(values), 1),
        }

    summary = {
        "temperature": build_summary(temps),
        "humidity": build_summary(hums),
        "soil_moisture": build_summary(soils),
        "light": build_summary(lights),
        "count": qs.count(),
        "last_timestamp": qs.last().timestamp if qs.exists() else None,
    }

    context = {
        "pot": pot,
        "summary": summary,
        "current_range": range_param,
        "range_options": [
            ("7d", "Últimos 7 dias"),
            ("30d", "Últimos 30 dias"),
            ("90d", "Últimos 90 dias"),
        ],
        "is_demo": is_demo(request),
    }
    return render(request, "customer/pot_history_page.html", context)


# ---------------------------
# GROUPS / FAVORITES
# ---------------------------


@customer_or_demo_required
def toggle_pot_in_group(request, group_id, pot_id):
    blocked = demo_block_writes(request)
    if blocked:
        return blocked

    active_user = get_active_user(request)
    group = get_object_or_404(PotGroup, pk=group_id, owner=active_user)
    pot = get_object_or_404(Pot, pk=pot_id, owner=active_user)

    if pot in group.pots.all():
        group.pots.remove(pot)
    else:
        group.pots.add(pot)

    return redirect("customer:pot_detail", pot_slug=pot.slug)


@customer_or_demo_required
def pot_groups_list(request):
    active_user = get_active_user(request)

    groups = PotGroup.objects.filter(owner=active_user).prefetch_related(
        Prefetch(
            "pots",
            queryset=Pot.objects.filter(owner=active_user).prefetch_related(
                "sensor_data"
            ),
        )
    )

    customer = Customer.objects.filter(user=active_user).first()
    favorite_pots = customer.pots_favoritos.all() if customer else Pot.objects.none()

    def safe_avg(values):
        values = [v for v in values if v is not None]
        return sum(values) / len(values) if values else None

    def classify_metric(value, bounds):
        if value is None or not bounds:
            return {"score": None, "state": "neutral"}
        lower, upper = bounds
        if lower is None and upper is None:
            return {"score": None, "state": "neutral"}
        if lower is not None and value < lower:
            return {"score": 45, "state": "low"}
        if upper is not None and value > upper:
            return {"score": 45, "state": "high"}
        return {"score": 90, "state": "ideal"}

    def label_for_score(score):
        if score is None:
            return "Sem dados", "Sem leituras suficientes para este grupo."
        if score >= 80:
            return "Boa", "Ambiente saudável na maior parte do dia."
        if score >= 60:
            return (
                "Atenção",
                "Algumas condições fora do ideal, vale ajustar rega ou luz.",
            )
        return "Crítica", "Várias leituras fora da faixa ideal, atenção redobrada."

    for group in groups:
        pots = list(group.pots.all())
        latest_readings = []
        for pot in pots:
            latest = pot.sensor_data.order_by("-timestamp").first()
            if latest:
                latest_readings.append(latest)

        if not latest_readings:
            group.health_summary = {
                "score": None,
                "label": "Sem dados",
                "tagline": "Sem leituras recentes para este grupo.",
            }
            continue

        temp_values, hum_air_values, hum_soil_values, light_values = [], [], [], []
        for d in latest_readings:
            r = d.readings_json or {}
            temp_values.append(r.get("temperature_air"))
            hum_air_values.append(r.get("humidity_air"))
            hum_soil_values.append(r.get("soil_moisture"))
            light_values.append(r.get("light"))

        avg_temp = safe_avg(temp_values)
        avg_hum_air = safe_avg(hum_air_values)
        avg_hum_soil = safe_avg(hum_soil_values)
        avg_light = safe_avg(light_values)

        ideal_temp = (
            safe_avg([p.plant.ideal_temperature_min for p in pots]),
            safe_avg([p.plant.ideal_temperature_max for p in pots]),
        )
        ideal_hum_air = (
            safe_avg([p.plant.ideal_humidity_min for p in pots]),
            safe_avg([p.plant.ideal_humidity_max for p in pots]),
        )
        ideal_hum_soil = (
            safe_avg([p.plant.ideal_soil_moisture_min for p in pots]),
            safe_avg([p.plant.ideal_soil_moisture_max for p in pots]),
        )
        ideal_light = (
            safe_avg([p.plant.ideal_light_min for p in pots]),
            safe_avg([p.plant.ideal_light_max for p in pots]),
        )

        metrics = [
            classify_metric(avg_temp, ideal_temp),
            classify_metric(avg_hum_air, ideal_hum_air),
            classify_metric(avg_hum_soil, ideal_hum_soil),
            classify_metric(avg_light, ideal_light),
        ]

        scores = [m["score"] for m in metrics if m["score"] is not None]
        health_score = round(sum(scores) / len(scores)) if scores else None
        label, tagline = label_for_score(health_score)

        group.health_summary = {
            "score": health_score,
            "label": label,
            "tagline": tagline,
        }

    context = {
        "groups": groups,
        "favorite_pots": favorite_pots,
        "is_demo": is_demo(request),
    }
    return render(request, "customer/pot_groups_list.html", context)


@customer_or_demo_required
def pot_group_create(request):
    blocked = demo_block_writes(request)
    if blocked:
        return blocked

    active_user = get_active_user(request)

    if request.method == "POST":
        form = PotGroupForm(request.POST, user=active_user)
        if form.is_valid():
            group = form.save(commit=False)
            group.owner = active_user
            group.save()
            form.save_m2m()
            return redirect("customer:pot_groups_list")
    else:
        form = PotGroupForm(user=active_user)

    return render(
        request,
        "customer/pot_group_form.html",
        {"form": form, "mode": "create", "is_demo": is_demo(request)},
    )


@customer_or_demo_required
def pot_group_edit(request, pk):
    blocked = demo_block_writes(request)
    if blocked:
        return blocked

    active_user = get_active_user(request)
    group = get_object_or_404(PotGroup, pk=pk, owner=active_user)

    if request.method == "POST":
        form = PotGroupForm(request.POST, instance=group, user=active_user)
        if form.is_valid():
            form.save()
            return redirect("customer:pot_groups_list")
    else:
        form = PotGroupForm(instance=group, user=active_user)

    return render(
        request,
        "customer/pot_group_form.html",
        {"form": form, "mode": "edit", "group": group, "is_demo": is_demo(request)},
    )


@customer_or_demo_required
def pot_group_delete(request, pk):
    blocked = demo_block_writes(request)
    if blocked:
        return blocked

    active_user = get_active_user(request)
    group = get_object_or_404(PotGroup, pk=pk, owner=active_user)

    if request.method == "POST":
        group.delete()
        return redirect("customer:pot_groups_list")

    return render(
        request,
        "customer/pot_group_delete_confirm.html",
        {"group": group, "is_demo": is_demo(request)},
    )


@customer_or_demo_required
def toggle_favorite(request, slug):
    blocked = demo_block_writes(request)
    if blocked:
        return blocked

    active_user = get_active_user(request)
    pot = get_object_or_404(Pot, slug=slug, owner=active_user)

    customer, _ = Customer.objects.get_or_create(user=active_user)

    if pot in customer.pots_favoritos.all():
        customer.pots_favoritos.remove(pot)
    else:
        customer.pots_favoritos.add(pot)

    referer = request.META.get("HTTP_REFERER")
    if referer:
        return redirect(referer)
    return redirect("customer:pot_detail", pot_slug=pot.slug)


@customer_or_demo_required
def provision_pot(request, pot_slug):
    blocked = demo_block_writes(request)
    if blocked:
        return blocked

    active_user = get_active_user(request)
    pot = get_object_or_404(Pot, slug=pot_slug, owner=active_user)
    return render(
        request,
        "customer/pot_provision.html",
        {"pot": pot, "is_demo": is_demo(request)},
    )


# ---------------------------
# HOME / DASHBOARD
# ---------------------------


@customer_or_demo_required
def index(request):
    active_user = get_active_user(request)

    sensores_ordenados = SensorData.objects.filter(pot__owner=active_user).order_by(
        "-timestamp"
    )
    all_pots = Pot.objects.filter(owner=active_user).prefetch_related(
        Prefetch("sensor_data", queryset=sensores_ordenados, to_attr="sensores")
    )

    view_mode = request.GET.get("view", "all")
    group_id = request.GET.get("group")

    groups = PotGroup.objects.filter(owner=active_user).prefetch_related("pots")
    customer = Customer.objects.filter(user=active_user).first()

    selected_group = None
    if group_id:
        selected_group = groups.filter(pk=group_id).first()
        if selected_group:
            pots = selected_group.pots.filter(owner=active_user)
        else:
            pots = all_pots
        current_filter_label = (
            selected_group.name if selected_group else "Todos os vasos"
        )
    elif view_mode == "favorites":
        if customer:
            pots = customer.pots_favoritos.filter(owner=active_user)
        else:
            pots = Pot.objects.none()
        current_filter_label = "Favoritos"
    else:
        pots = all_pots
        current_filter_label = "Todos os vasos"

    ultimos_dados = []
    for p in all_pots:
        sensores = getattr(p, "sensores", None)
        if sensores:
            ultimos_dados.append(sensores[0])

    if ultimos_dados:

        def safe_get(d, key):
            value = (d.readings_json or {}).get(key)
            return value if value is not None else 0

        avg_temp = sum(safe_get(d, "temperature_air") for d in ultimos_dados) / len(
            ultimos_dados
        )
        avg_hum_air = sum(safe_get(d, "humidity_air") for d in ultimos_dados) / len(
            ultimos_dados
        )
        avg_hum_soil = sum(safe_get(d, "soil_moisture") for d in ultimos_dados) / len(
            ultimos_dados
        )
        avg_light = sum(safe_get(d, "light") for d in ultimos_dados) / len(
            ultimos_dados
        )
        last_update = max(d.timestamp for d in ultimos_dados)
    else:
        avg_temp = avg_hum_air = avg_hum_soil = avg_light = last_update = None

    def safe_avg(values):
        values = [v for v in values if v is not None]
        return sum(values) / len(values) if values else None

    ideal_ranges = {
        "temperature": (
            safe_avg([p.plant.ideal_temperature_min for p in all_pots]),
            safe_avg([p.plant.ideal_temperature_max for p in all_pots]),
        ),
        "humidity_air": (
            safe_avg([p.plant.ideal_humidity_min for p in all_pots]),
            safe_avg([p.plant.ideal_humidity_max for p in all_pots]),
        ),
        "soil_moisture": (
            safe_avg([p.plant.ideal_soil_moisture_min for p in all_pots]),
            safe_avg([p.plant.ideal_soil_moisture_max for p in all_pots]),
        ),
        "light": (
            safe_avg([p.plant.ideal_light_min for p in all_pots]),
            safe_avg([p.plant.ideal_light_max for p in all_pots]),
        ),
    }

    def classify(value, bounds):
        lower, upper = bounds
        if value is None:
            return {
                "state": "neutral",
                "label": "Sem dados",
                "hint": "Aguardando leituras do sensor.",
                "score": 50,
            }
        if lower is not None and value < lower:
            return {
                "state": "low",
                "label": "Baixa",
                "hint": "Abaixo do ideal — ajuste hoje para estabilizar.",
                "score": 45,
            }
        if upper is not None and value > upper:
            return {
                "state": "high",
                "label": "Alta",
                "hint": "Acima do ideal — monitore e corrija em breve.",
                "score": 45,
            }
        return {
            "state": "ideal",
            "label": "Ideal",
            "hint": "Perfeito para a maioria das espécies deste espaço.",
            "score": 90,
        }

    conditions = [
        {
            "title": "Temperatura do ar",
            "value": f"{avg_temp:.1f}°C" if avg_temp is not None else "--",
            **classify(avg_temp, ideal_ranges["temperature"]),
            "link": request.build_absolute_uri("/customer/"),
        },
        {
            "title": "Umidade do ar",
            "value": f"{avg_hum_air:.0f}%" if avg_hum_air is not None else "--",
            **classify(avg_hum_air, ideal_ranges["humidity_air"]),
            "link": request.build_absolute_uri("/customer/"),
        },
        {
            "title": "Umidade do solo",
            "value": f"{avg_hum_soil:.0f}%" if avg_hum_soil is not None else "--",
            **classify(avg_hum_soil, ideal_ranges["soil_moisture"]),
            "link": (
                request.build_absolute_uri(f"/customer/{all_pots[0].slug}/history")
                if all_pots
                else None
            ),
        },
        {
            "title": "Luz",
            "value": f"{avg_light:.0f} lx" if avg_light is not None else "--",
            **classify(avg_light, ideal_ranges["light"]),
            "link": (
                request.build_absolute_uri(f"/customer/{all_pots[0].slug}/history")
                if all_pots
                else None
            ),
        },
    ]

    scored = [c["score"] for c in conditions if c.get("score")]
    health_score = round(sum(scored) / len(scored)) if scored else None

    today = timezone.localdate()
    tasks_qs = Task.objects.filter(user=active_user, is_done=False)

    tasks_today = (
        tasks_qs.filter(Q(due_date__lte=today) | Q(priority="high"))
        .annotate(
            priority_val=Case(
                When(priority="high", then=1),
                When(priority="normal", then=2),
                When(priority="low", then=3),
                default=2,
                output_field=IntegerField(),
            )
        )
        .order_by("priority_val", "due_date", "-created_at")[:6]
    )

    story = (
        "Hoje foi um bom dia para suas plantas 🌱 Nenhum alerta crítico detectado."
        if health_score and health_score >= 80
        else "Suas plantas ficaram fora da faixa ideal em alguns momentos — ajuste a rega e a luz."
    )

    context = {
        "pots": pots,
        "all_pots": all_pots,
        "avg_temp": avg_temp,
        "avg_hum_air": avg_hum_air,
        "avg_hum_soil": avg_hum_soil,
        "avg_light": avg_light,
        "last_update": last_update,
        "conditions": conditions,
        "health_score": health_score,
        "story": story,
        "tasks": tasks_today,
        "summary_delta": {
            "temp": "estável vs. ontem",
            "humidity": "↑ 5% vs. ontem",
            "light": "igual à média da semana",
            "soil": "↑ 3% vs. ontem",
        },
        "groups": groups,
        "view_mode": view_mode,
        "selected_group": selected_group,
        "selected_env": current_filter_label,
        "is_demo": is_demo(request),
    }
    return render(request, "customer/index.html", context)


# ---------------------------
# POTS
# ---------------------------


@customer_or_demo_required
def pot_create(request):
    blocked = demo_block_writes(request)
    if blocked:
        return blocked

    created_pot = None
    form = PotCreateForm()

    if request.method == "POST":
        form = PotCreateForm(request.POST)
        if form.is_valid():
            created_pot = form.save(
                user=request.user
            )  # aqui é real, porque demo já bloqueia
            messages.success(
                request,
                "Vaso criado com sucesso! Configure o sensor com o token gerado.",
            )
            form = PotCreateForm()

    return render(
        request,
        "customer/pot_create.html",
        {"form": form, "created_pot": created_pot, "is_demo": is_demo(request)},
    )


@customer_or_demo_required
@require_GET
def search_plants(request):
    term = request.GET.get("q", "").strip()
    queryset = Plant.objects.all()

    if term:
        queryset = queryset.filter(name__icontains=term)

    results = list(queryset.order_by("name")[:10].values("id", "name", "plant_type"))
    return JsonResponse({"results": results})


class PotDetailView(CustomerOrDemoRequiredMixin, DetailView):
    model = Pot
    template_name = "customer/pot_detail.html"
    context_object_name = "pot"
    slug_url_kwarg = "pot_slug"
    slug_field = "slug"

    def get_queryset(self):
        active_user = get_active_user(self.request)
        return super().get_queryset().filter(owner=active_user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        active_user = get_active_user(self.request)

        try:
            latest = (
                SensorData.objects.filter(pot=self.object)
                .latest("timestamp")
                .readings_json
            )
            context["latest_sensor_data"] = latest or {}
        except SensorData.DoesNotExist:
            context["latest_sensor_data"] = {}

        context["has_sensor_data"] = SensorData.objects.filter(pot=self.object).exists()
        context["health"] = self._compute_health()

        customer = Customer.objects.filter(user=active_user).first()
        context["is_favorite"] = bool(
            customer and customer.pots_favoritos.filter(pk=self.object.pk).exists()
        )

        groups = PotGroup.objects.filter(owner=active_user)
        pot_groups_ids = set(self.object.pots_of_group.values_list("id", flat=True))

        context["groups"] = groups
        context["pot_groups_ids"] = pot_groups_ids
        context["is_demo"] = is_demo(self.request)

        return context

    def _compute_health(self):
        window_start = timezone.now() - timedelta(days=7)
        samples = list(
            SensorData.objects.filter(pot=self.object, timestamp__gte=window_start)
            .order_by("timestamp")
            .values("timestamp", "readings_json")
        )

        soil_readings = [
            (s["readings_json"] or {}).get("soil_moisture") for s in samples
        ]
        light_readings = [(s["readings_json"] or {}).get("light") for s in samples]
        air_humidity = [(s["readings_json"] or {}).get("humidity") for s in samples]
        timestamps = [s["timestamp"] for s in samples]

        plant = self.object.plant

        def clamp(value):
            return max(0, min(100, int(round(value))))

        def range_score(values, min_allowed, max_allowed):
            valid = [v for v in values if v is not None]
            if not valid:
                return None
            in_range = [v for v in valid if min_allowed <= v <= max_allowed]
            return clamp((len(in_range) / len(valid)) * 100)

        def watering_score():
            valid_pairs = [
                (ts, val)
                for ts, val in zip(timestamps, soil_readings)
                if val is not None
            ]
            if len(valid_pairs) < 2:
                return None

            soil_values = [v for _, v in valid_pairs]
            deltas = [
                abs(current - previous)
                for previous, current in zip(soil_values, soil_values[1:])
            ]

            ideal_span = max(
                plant.ideal_soil_moisture_max - plant.ideal_soil_moisture_min, 1
            )
            avg_delta = sum(deltas) / len(deltas)
            variability_penalty = min(1.0, avg_delta / (ideal_span * 1.5))

            gaps = [
                (later - earlier).total_seconds() / 3600
                for (earlier, _), (later, _) in zip(valid_pairs, valid_pairs[1:])
            ]
            avg_gap = sum(gaps) / len(gaps) if gaps else 0
            cadence_penalty = min(1.0, max(0.0, (avg_gap - 36) / 48))

            score = 100 - (variability_penalty * 60 + cadence_penalty * 40)
            return clamp(score)

        def problems_score():
            total_checks = 0
            out_of_range = 0

            for val in soil_readings:
                if val is None:
                    continue
                total_checks += 1
                if (
                    val < plant.ideal_soil_moisture_min
                    or val > plant.ideal_soil_moisture_max
                ):
                    out_of_range += 1

            for val in air_humidity:
                if val is None:
                    continue
                total_checks += 1
                if val < plant.ideal_humidity_min or val > plant.ideal_humidity_max:
                    out_of_range += 1

            for val in light_readings:
                if val is None:
                    continue
                total_checks += 1
                if val < plant.ideal_light_min or val > plant.ideal_light_max:
                    out_of_range += 1

            if total_checks == 0:
                return None

            return clamp(100 - (out_of_range / total_checks) * 100)

        humidity_score = range_score(
            soil_readings, plant.ideal_soil_moisture_min, plant.ideal_soil_moisture_max
        )
        light_score = range_score(
            light_readings, plant.ideal_light_min, plant.ideal_light_max
        )
        watering_regularidade = watering_score()
        problemas_score = problems_score()

        axis_scores = {
            "humidity": humidity_score,
            "light": light_score,
            "watering": watering_regularidade,
            "problems": problemas_score,
        }

        valid_scores = [score for score in axis_scores.values() if score is not None]
        overall_score = (
            clamp(sum(valid_scores) / len(valid_scores)) if valid_scores else None
        )

        def label(score):
            if score is None:
                return "Sem dados suficientes"
            if score >= 85:
                return "Excelente"
            if score >= 70:
                return "Boa"
            if score >= 50:
                return "Moderada"
            return "Crítica"

        actions = []

        def add_action(key, a_type, level, title, message, impact):
            actions.append(
                {
                    "key": key,
                    "type": a_type,  # watering | light | environment | routine
                    "level": level,  # info | warning | critical
                    "title": title,
                    "message": message,
                    "impact": impact,  # número (ex: 12) pra ordenar
                }
            )

        # 1) Solo fora do ideal
        if humidity_score is not None and humidity_score < 70:
            add_action(
                "watering_out_of_range",
                "watering",
                "critical" if humidity_score < 40 else "warning",
                "Umidade do solo fora da faixa ideal",
                "Regue o vaso hoje e verifique se a drenagem está funcionando.",
                15 if humidity_score < 40 else 10,
            )

        # 2) Luz insuficiente
        if light_score is not None and light_score < 70:
            add_action(
                "light_low",
                "light",
                "warning" if light_score >= 40 else "critical",
                "Pouca luz para esta espécie",
                "Mova o vaso para um local mais iluminado por 2–3 dias e compare as leituras.",
                12 if light_score < 40 else 8,
            )

        # 3) Regas irregulares
        if watering_regularidade is not None and watering_regularidade < 65:
            add_action(
                "routine_irregular",
                "routine",
                "info" if watering_regularidade >= 45 else "warning",
                "Ciclo de rega inconsistente",
                "Tente manter intervalos mais regulares entre as regas para estabilizar a umidade.",
                7,
            )

        # 4) Histórico de problemas (geral)
        if problemas_score is not None and problemas_score < 75:
            add_action(
                "environment_unstable",
                "environment",
                "info" if problemas_score >= 55 else "warning",
                "Ambiente instável",
                "Evite mudanças bruscas (correntes de ar, sol direto repentino) e monitore por 48h.",
                6,
            )

        # ordena por impacto e limita
        actions = sorted(actions, key=lambda a: a["impact"], reverse=True)[:3]

        potential_delta = sum(a["impact"] for a in actions)
        potential_score = None
        if overall_score is not None:
            potential_score = min(100, int(overall_score) + potential_delta)

        existing_tasks = set(
            Task.objects.filter(
                pot=self.object,
                is_auto=True,
                source="health_insight",
                is_done=False,
            ).values_list("title", flat=True)
        )

        for a in actions:
            a["already_created"] = a["title"] in existing_tasks

            # -------------------------
        # AÇÕES IMEDIATAS (baseadas na última leitura válida)
        # -------------------------
        immediate_actions = []

        def add_now(key, a_type, level, title, message, impact):
            immediate_actions.append(
                {
                    "key": key,
                    "type": a_type,
                    "level": level,  # info | warning | critical
                    "title": title,
                    "message": message,
                    "impact": int(impact),
                }
            )

        def last_valid(values):
            for v in reversed(values):
                if v is not None:
                    return v
            return None

        last_soil = last_valid(soil_readings)
        last_light = last_valid(light_readings)
        last_hum_air = last_valid(air_humidity)

        # SOLO (AGORA)
        if (
            last_soil is not None
            and plant.ideal_soil_moisture_min is not None
            and plant.ideal_soil_moisture_max is not None
        ):
            if last_soil < plant.ideal_soil_moisture_min:
                add_now(
                    "now_soil_low",
                    "watering",
                    (
                        "critical"
                        if last_soil < (plant.ideal_soil_moisture_min * 0.8)
                        else "warning"
                    ),
                    "Solo seco agora",
                    "Regue o vaso hoje (de preferência agora) e confira se a água está penetrando no substrato.",
                    15,
                )
            elif last_soil > plant.ideal_soil_moisture_max:
                add_now(
                    "now_soil_high",
                    "watering",
                    "warning",
                    "Solo encharcado agora",
                    "Evite regar. Verifique drenagem e se o prato não está acumulando água.",
                    12,
                )

        # LUZ (AGORA) — baixa vs alta
        if (
            last_light is not None
            and plant.ideal_light_min is not None
            and plant.ideal_light_max is not None
        ):
            if last_light < plant.ideal_light_min:
                add_now(
                    "now_light_low",
                    "light",
                    "warning",
                    "Pouca luz agora",
                    "Aproxime da janela ou aumente luz indireta por algumas horas e monitore.",
                    10,
                )
            elif last_light > plant.ideal_light_max:
                add_now(
                    "now_light_high",
                    "light",
                    (
                        "warning"
                        if last_light < (plant.ideal_light_max * 1.4)
                        else "critical"
                    ),
                    "Luz acima do ideal agora",
                    "Afaste do sol direto / use meia-sombra nas próximas horas para evitar estresse.",
                    12,
                )

        # UMIDADE DO AR (AGORA)
        if (
            last_hum_air is not None
            and plant.ideal_humidity_min is not None
            and plant.ideal_humidity_max is not None
        ):
            if last_hum_air < plant.ideal_humidity_min:
                add_now(
                    "now_air_humidity_low",
                    "environment",
                    "info",
                    "Ar seco agora",
                    "Evite ar-condicionado direto e considere umidificar o ambiente (bandeja com água / nebulização leve).",
                    6,
                )
            elif last_hum_air > plant.ideal_humidity_max:
                add_now(
                    "now_air_humidity_high",
                    "environment",
                    "info",
                    "Ar úmido demais agora",
                    "Melhore ventilação e evite excesso de água parada perto do vaso.",
                    6,
                )

        # ordena e limita (rápidas e poucas)
        immediate_actions = sorted(
            immediate_actions, key=lambda a: a["impact"], reverse=True
        )[:3]

        return {
            "overall": {"score": overall_score, "label": label(overall_score)},
            "axes": [
                {
                    "name": "Umidade do solo",
                    "score": humidity_score,
                    "description": "Tempo dentro da faixa ideal de umidade.",
                },
                {
                    "name": "Luz",
                    "score": light_score,
                    "description": "Exposição adequada conforme a espécie.",
                },
                {
                    "name": "Regularidade das regas",
                    "score": watering_regularidade,
                    "description": "Quão estável é o ciclo de rega e reposição de umidade.",
                },
                {
                    "name": "Histórico de problemas",
                    "score": problemas_score,
                    "description": "Alertas e leituras fora da faixa nas últimas semanas.",
                },
            ],
            "actions": actions,
            "potential": {
                "score": potential_score,
                "delta": potential_delta if overall_score is not None else None,
            },
            "immediate_actions": immediate_actions,
        }


# ---------------------------
# AUTH (normal)
# ---------------------------


def login(request):
    form = LoginForm(request)

    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth.login(request, user)
            messages.success(request, "Logado com sucesso!")
            return redirect("customer:index")

        messages.error(request, "Login invalido!")

    return render(request, "customer/login.html", {"form": form})


def register(request):
    form = RegisterForm()

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Usuario registrado!")
            return redirect("customer:login")

    return render(request, "customer/register.html", {"form": form})


def logout_view(request):
    auth.logout(request)
    return redirect("customer:login")
