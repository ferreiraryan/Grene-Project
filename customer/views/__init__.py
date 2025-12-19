from django.shortcuts import render
from .views_demo import *

from .auth_form import *
from .customers_views import *


def grafico_d3(request):
    return render(request, "customer/biblioteca_d3/d3.html")
