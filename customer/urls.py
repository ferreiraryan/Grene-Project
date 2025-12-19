from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from customer import views
from customer.views.customers_views import (
    pot_history_api,
    task_delete,
    task_list,
    task_toggle_done,
)
from customer.views.views_demo import (
    demo_enter,
    demo_exit,
)

app_name = "customer"

urlpatterns = [
    path("", views.index, name="index"),
    path("login/", views.login, name="login"),
    path("register/", views.register, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("pots/novo/", views.pot_create, name="pot_create"),
    path("plants/search/", views.search_plants, name="plant_search"),
    path("pots/<slug:pot_slug>/", views.PotDetailView.as_view(), name="pot_detail"),
    path(
        "pots/<slug:pot_slug>/history/", views.pot_historical_data, name="pot_history"
    ),
    path("grafico/", views.grafico_d3, name="grafico_d3"),
    path("<slug:pot_slug>/latest-data/", views.pot_latest_data, name="pot_latest_data"),
    path("pots/<slug:pot_slug>/provision/", views.provision_pot, name="pot_provision"),
    # customer/urls.py
    path("pot/<slug:slug>/favorite/", views.toggle_favorite, name="toggle_favorite"),
    path("groups/", views.pot_groups_list, name="pot_groups_list"),
    path("groups/create/", views.pot_group_create, name="pot_group_create"),
    path("groups/<int:pk>/edit/", views.pot_group_edit, name="pot_group_edit"),
    path("groups/<int:pk>/delete/", views.pot_group_delete, name="pot_group_delete"),
    path(
        "groups/<int:group_id>/toggle/<int:pot_id>/",
        views.toggle_pot_in_group,
        name="toggle_pot_in_group",
    ),
    path("pots/<slug:pot_slug>/history/", pot_history_api, name="pot_history_api"),
    path(
        "pots/<slug:pot_slug>/history/page/",
        views.pot_history_page,
        name="pot_history_page",
    ),
    # TAREFAS
    path("tasks/", views.task_list, name="task_list"),
    path("tasks/create/", views.task_create, name="task_create"),
    path(
        "<slug:pot_slug>/health-actions/create-task/",
        views.create_task_from_health_action,
        name="health_action_create_task",
    ),
    path(
        "pots/<slug:pot_slug>/tasks/create/",
        views.task_create_for_pot,
        name="task_create_for_pot",
    ),
    path("tasks/<int:pk>/done/", views.task_toggle_done, name="task_toggle_done"),
    path("tasks/<int:pk>/delete/", views.task_delete, name="task_delete"),
    path(
        "tasks/<int:pk>/toggle/",
        views.task_toggle_status,
        name="task_toggle_status",
    ),
    path("tasks/<int:pk>/dismiss", views.task_dismiss, name="task_dismiss"),
    path("tasks/<int:pk>/", views.task_detail, name="task_detail"),
    # DEMO
    path("demo/enter/", demo_enter, name="demo_enter"),
    path("demo/exit/", demo_exit, name="demo_exit"),
]
