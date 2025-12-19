from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import auth

from customer.form import RegisterForm, LoginForm



def login(request):

    form = LoginForm(request)
    
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        
        if form.is_valid():
            user = form.get_user()
            auth.login(request, user)
            messages.success(request,"Logado com sucesso!")
            return redirect('customer:index')
        
        messages.error(request, 'Login invalido!')
        

    return render(
        request,
        'customer/login.html',
        {
            'form': form
        }
    )
    
def register(request):
    form = RegisterForm()
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request,'Usuario registrado!')
            return redirect('customer:login')
            
    
    return render(
        request,
        'customer/register.html',
        {
            'form': form
        }
    )
    
    
@login_required(login_url='customer:login')
def logout_view(request):
    auth.logout(request)
    return redirect('customer:login')