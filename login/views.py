from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.urls import reverse

# Create your views here.
from django.contrib.auth.forms import UserCreationForm
from .forms import CadastroForm, PerfilForm
from .models import Perfil
from .authz import is_administrador


class LoginPorPerfilView(LoginView):
    template_name = "login.html"

    def get_success_url(self):
        redirect_url = self.get_redirect_url()
        if redirect_url:
            return redirect_url
        if is_administrador(self.request.user):
            if not self.request.user.is_staff:
                self.request.user.is_staff = True
                self.request.user.save(update_fields=['is_staff'])
            return reverse('admin:index')
        return reverse('dashboard')

#view do login
@login_required
def dashboard(request):
    is_admin = is_administrador(request.user)
    if not is_admin and not Perfil.objects.filter(usuario=request.user, tipo_usuario='cliente').exists():
        return redirect('login')

    return render(request, "dashboard.html", {'is_admin': is_admin})

# view do perfil
@login_required
def perfil(request):
    form = PerfilForm(request.POST or None, user=request.user)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            return redirect("perfil")

    return render(request, "perfil.html", {'form': form})

#view de cadastro
def cadastro(request):
    if request.method == 'POST':
        form = CadastroForm(request.POST)

        if form.is_valid():
            usuario = form.save()
            Perfil.objects.create(usuario=usuario, tipo_usuario='cliente')
            return redirect('login')
    else:
        form = CadastroForm()
    return render(request, 'cadastro.html',{'form':form})