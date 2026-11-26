from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from .forms import ContatoForm
from .models import Contato
from login.authz import is_administrador

def novo_contato(request):
    if request.method == 'POST':
        form = ContatoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mensagem enviada. Obrigado por entrar em contato.')
            return redirect('novo_contato')
    else:
        form = ContatoForm()
    return render(request, 'novo_contato.html', {'form': form})


@user_passes_test(is_administrador)
def gerenciar_contatos(request):
    contatos = Contato.objects.order_by('-id')
    return render(request, 'gerenciar_contatos.html', {'contatos': contatos})


@user_passes_test(is_administrador)
@require_POST
def excluir_contato(request, id_contato):
    contato = get_object_or_404(Contato, id=id_contato)
    contato.delete()
    messages.success(request, 'Contato excluído.')
    return redirect('gerenciar_contatos')