import math
import random
from datetime import datetime, timedelta, time as dtime

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db import transaction

from customer.models import Customer, Pot, SensorData, Task
from plantCatalogue.models import Plant


DEMO_EMAIL = "demo@grene.app"
DEMO_USERNAME = "demo"
DEMO_PASSWORD = None  # não precisa, porque demo não loga


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def choose_plants():
    """
    Tenta pegar plantas "comuns". Se não tiver, pega qualquer uma.
    """
    qs = Plant.objects.all()
    if not qs.exists():
        return []
    # tenta priorizar por nome, se existirem
    preferred = [
        "Jiboia",
        "Manjericão",
        "Hortelã",
        "Zamioculca",
        "Suculenta",
        "Samambaia",
    ]
    picked = []
    for name in preferred:
        p = qs.filter(name__icontains=name).first()
        if p:
            picked.append(p)
    if len(picked) < 4:
        # completa com plantas aleatórias
        remaining = list(
            qs.exclude(id__in=[p.id for p in picked]).order_by("?")[: (4 - len(picked))]
        )
        picked.extend(remaining)
    return picked[:4]


def day_light_lux(local_dt: datetime, peak_lux: int = 1200) -> int:
    """
    Simula luz com ciclo diário (0 à noite, pico no meio do dia).
    """
    hour = local_dt.hour + local_dt.minute / 60.0
    # “dia” entre 6h e 19h
    if hour < 6 or hour > 19:
        base = 0
    else:
        # seno com pico ~12:30
        x = (hour - 6) / (13)  # 0..1
        base = math.sin(x * math.pi)  # 0..1..0
    noise = random.uniform(-0.08, 0.08)
    val = peak_lux * max(0.0, base + noise)
    return int(clamp(val, 0, peak_lux))


def smooth_air_temp(local_dt: datetime, base: float = 24.0, amp: float = 2.2) -> float:
    """
    Temperatura com variação suave ao longo do dia.
    """
    hour = local_dt.hour + local_dt.minute / 60.0
    # pico fim da tarde
    phase = (hour - 15) / 24.0 * 2 * math.pi
    val = base + amp * math.cos(phase) + random.uniform(-0.3, 0.3)
    return float(round(val, 1))


def smooth_air_humidity(
    local_dt: datetime, base: float = 55.0, amp: float = 8.0
) -> float:
    """
    Umidade do ar (tende a ser maior de madrugada).
    """
    hour = local_dt.hour + local_dt.minute / 60.0
    phase = (hour - 4) / 24.0 * 2 * math.pi
    val = base + amp * math.cos(phase) + random.uniform(-1.5, 1.5)
    return float(round(clamp(val, 25.0, 85.0), 1))


def simulate_soil_moisture_series(
    start_dt: datetime,
    end_dt: datetime,
    interval_minutes: int,
    start_value: float,
    dry_rate_per_hour: float,
    watering_min_gap_hours: int = 36,
    watering_max_gap_hours: int = 96,
    watering_boost: float = 25.0,
):
    """
    Gera uma série de umidade do solo:
    - cai lentamente com o tempo
    - sobe em "degrau" quando ocorre 'rega' (evento)
    """
    current = start_value
    t = start_dt
    next_watering = start_dt + timedelta(
        hours=random.randint(watering_min_gap_hours, watering_max_gap_hours)
    )

    series = []
    while t <= end_dt:
        # queda contínua
        hours = interval_minutes / 60.0
        current -= dry_rate_per_hour * hours

        # rega ocasional
        if t >= next_watering:
            current += watering_boost + random.uniform(-6, 6)
            next_watering = t + timedelta(
                hours=random.randint(watering_min_gap_hours, watering_max_gap_hours)
            )

        # ruído pequeno
        current += random.uniform(-1.2, 1.2)
        current = clamp(current, 5.0, 95.0)

        series.append((t, float(round(current, 1))))
        t += timedelta(minutes=interval_minutes)

    return series


class Command(BaseCommand):
    help = "Cria/atualiza o usuário demo, vasos demo e entope o histórico com SensorData realista."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=60)
        parser.add_argument("--interval", type=int, default=15)  # minutos
        parser.add_argument("--recent-days", type=int, default=2)
        parser.add_argument("--recent-interval", type=int, default=2)  # minutos
        parser.add_argument("--pots", type=int, default=4)
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Apaga dados demo (pots+sensor+tasks) e recria tudo.",
        )

    @transaction.atomic
    def handle(self, *args, **opts):
        days = opts["days"]
        interval = opts["interval"]
        recent_days = opts["recent_days"]
        recent_interval = opts["recent_interval"]
        pot_count = opts["pots"]
        reset = opts["reset"]

        User = get_user_model()

        demo_user, created = User.objects.get_or_create(
            email=DEMO_EMAIL,
            defaults={"username": DEMO_USERNAME},
        )
        if created:
            # senha aleatória (não vai ser usada)
            demo_user.set_password(User.objects.make_random_password())
            demo_user.save()

        Customer.objects.get_or_create(user=demo_user)

        if reset:
            self.stdout.write(
                self.style.WARNING("Reset habilitado: apagando dados demo...")
            )
            Task.objects.filter(user=demo_user).delete()
            SensorData.objects.filter(pot__owner=demo_user).delete()
            Pot.objects.filter(owner=demo_user).delete()

        plants = choose_plants()
        if not plants:
            self.stdout.write(
                self.style.ERROR(
                    "Nenhuma Plant encontrada no plantCatalogue. Crie/importe plantas antes."
                )
            )
            return

        # nomes bonitos (efeito portfólio)
        pot_names = [
            "Vaso da Sala",
            "Horta da Cozinha",
            "Jiboia do Escritório",
            "Cantinho da Janela",
            "Varanda (Teste de Luz)",
        ][:pot_count]

        # cria/garante pots
        pots = []
        for i in range(pot_count):
            plant = plants[i % len(plants)]
            name = pot_names[i]
            pot, _ = Pot.objects.get_or_create(
                owner=demo_user,
                name=name,
                defaults={"plant": plant},
            )
            # se já existia, garante plant preenchida
            if pot.plant_id != plant.id:
                pot.plant = plant
                pot.save(update_fields=["plant"])
            pots.append(pot)

        # tarefas fake (bonitas pro dashboard)
        Task.objects.get_or_create(
            user=demo_user,
            title="Verificar drenagem do vaso",
            defaults={
                "description": "Cheque se a água está escoando bem após a rega.",
                "priority": "normal",
                "is_done": False,
                "is_auto": False,
                "due_date": timezone.localdate() + timedelta(days=1),
                "source": "demo",
            },
        )
        Task.objects.get_or_create(
            user=demo_user,
            title="Ajustar vaso para mais luz",
            defaults={
                "description": "Mover para perto da janela por 3 dias e comparar leituras.",
                "priority": "high",
                "is_done": False,
                "is_auto": True,
                "due_date": timezone.localdate(),
                "source": "demo",
            },
        )

        now = timezone.now()
        start = now - timedelta(days=days)

        # para não “explodir” o banco: apaga sensorData demo só no intervalo que vamos recriar
        # (assim você pode rodar seed de novo sem duplicar)
        SensorData.objects.filter(
            pot__owner=demo_user, timestamp__gte=start - timedelta(days=1)
        ).delete()

        # janelas: antiga (interval), recente (recent_interval)
        split = now - timedelta(days=recent_days)

        self.stdout.write(
            self.style.SUCCESS(
                f"Gerando leituras demo: {days} dias (interval {interval}m) + últimos {recent_days} dias ({recent_interval}m)"
            )
        )

        total_created = 0

        for pot in pots:
            # parâmetros por vaso pra não ficar tudo igual
            peak_lux = random.choice([900, 1200, 1600, 2200])
            base_temp = random.choice([23.5, 24.0, 24.8, 25.2])
            base_hum = random.choice([48.0, 55.0, 60.0])

            start_soil = random.uniform(45, 75)
            dry_rate = random.uniform(0.6, 1.3)  # % por hora (simulação)
            boost = random.uniform(18, 32)

            # série “antiga”
            soil_old = simulate_soil_moisture_series(
                start_dt=start,
                end_dt=split,
                interval_minutes=interval,
                start_value=start_soil,
                dry_rate_per_hour=dry_rate,
                watering_boost=boost,
            )

            # continua do último valor pro recente
            last_soil = soil_old[-1][1] if soil_old else start_soil
            soil_recent = simulate_soil_moisture_series(
                start_dt=split,
                end_dt=now,
                interval_minutes=recent_interval,
                start_value=last_soil,
                dry_rate_per_hour=dry_rate,
                watering_boost=boost,
            )

            rows = []

            for t, soil in soil_old + soil_recent:
                local_dt = timezone.localtime(t)

                temp = smooth_air_temp(local_dt, base=base_temp)
                hum = smooth_air_humidity(local_dt, base=base_hum)

                readings = {
                    # padrão novo
                    "temperature_air": temp,
                    "humidity_air": hum,
                    # compatibilidade com código antigo / templates
                    "temperature": temp,
                    "humidity": hum,
                    "soil_moisture": float(soil),
                    "light": day_light_lux(local_dt, peak_lux=peak_lux),
                    "wifi_rssi": int(clamp(-55 + random.uniform(-12, 6), -90, -35)),
                    "battery": int(
                        clamp(
                            92
                            - ((now - t).total_seconds() / 86400)
                            * random.uniform(0.02, 0.08),
                            55,
                            100,
                        )
                    ),
                }

                rows.append(SensorData(pot=pot, readings_json=readings))

            SensorData.objects.bulk_create(rows, batch_size=2000)
            total_created += len(rows)

            self.stdout.write(f"  - {pot.name}: {len(rows)} leituras")

        # deixa 1-2 pots como favoritos pra ficar bonito
        customer = Customer.objects.get(user=demo_user)
        customer.pots_favoritos.set(pots[:2])

        self.stdout.write(
            self.style.SUCCESS(
                f"✅ Seed demo concluído. Leituras criadas: {total_created}"
            )
        )
        self.stdout.write(
            self.style.SUCCESS(f"Demo user: {DEMO_EMAIL} | Pots: {len(pots)}")
        )
