from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.http import Http404
from django.views.decorators.http import require_POST

from .forms import FormServico, FormIntegrante
from .supabase_client import supabase
from .models import Servico, Categoria, Pedido
from .serializers import CategoriaSerializer
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import BasePermission
from rest_framework import status
import requests

from django.db.models import Avg, Count
from login.authz import is_administrador, is_cliente


class PermissaoAdministrador(BasePermission):
    def has_permission(self, request, view):
        return is_administrador(request.user)


# ---------------------------------------------------------------------

@user_passes_test(is_administrador)
def relatorios(request):
    servicos = Servico.objects.all()
    total_servicos = servicos.count()
    servicos_ativos = servicos.filter(ativo=True).count()
    servicos_inativos = servicos.filter(ativo=False).count()
    preco_medio = servicos.aggregate(valor=Avg('preco'))['valor'] or 0
    categorias_query = servicos.values('categoria__nome').annotate(quantidade=Count('id')).order_by('-quantidade')
    categorias_brutas = [
        {'nome': item['categoria__nome'] or 'Sem categoria', 'quantidade': item['quantidade']}
        for item in categorias_query
    ]
    maior_categoria = max((item['quantidade'] for item in categorias_brutas), default=0)
    categorias = [
        {
            **item,
            'percentual': round(item['quantidade'] / maior_categoria * 100) if maior_categoria else 0,
        }
        for item in categorias_brutas
    ]

    faixas_brutas = [
        ('Até R$ 500', servicos.filter(preco__lte=500).count()),
        ('R$ 501 a R$ 1.500', servicos.filter(preco__gt=500, preco__lte=1500).count()),
        ('Acima de R$ 1.500', servicos.filter(preco__gt=1500).count()),
    ]
    maior_faixa = max((quantidade for _, quantidade in faixas_brutas), default=0)
    faixas_preco = [
        {
            'nome': nome,
            'quantidade': quantidade,
            'percentual': round(quantidade / maior_faixa * 100) if maior_faixa else 0,
        }
        for nome, quantidade in faixas_brutas
    ]
    percentual_ativos = round(servicos_ativos / total_servicos * 100) if total_servicos else 0
    chart_data = {
        'categorias': {
            'labels': [item['nome'] for item in categorias],
            'valores': [item['quantidade'] for item in categorias],
        },
        'status': {'labels': ['Ativos', 'Inativos'], 'valores': [servicos_ativos, servicos_inativos]},
        'faixas': {
            'labels': [item['nome'] for item in faixas_preco],
            'valores': [item['quantidade'] for item in faixas_preco],
        },
    }
    
    return render(request, 'relatorio.html', {
        'total_servicos': total_servicos,
        'servicos_ativos': servicos_ativos,
        'servicos_inativos': servicos_inativos,
        'preco_medio': preco_medio,
        'total_categorias': Categoria.objects.filter(ativo=True).count(),
        'percentual_ativos': percentual_ativos,
        'categorias': categorias,
        'faixas_preco': faixas_preco,
        'servicos_destaque': servicos.select_related('categoria').order_by('-preco')[:5],
        'chart_data': chart_data,
    })
# ---------------------------------------------------------------------

@api_view(['GET', 'POST'])
@permission_classes([PermissaoAdministrador])
def categoriasAPI(request):
    if request.method == 'GET':
        categorias = Categoria.objects.all()
        serializer = CategoriaSerializer(categorias, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = CategoriaSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# ---------------------------------------------------------------------

@api_view(['GET', 'DELETE', 'PUT'])
@permission_classes([PermissaoAdministrador])
def categoriaAPI(request, id_categoria):

    categoria = get_object_or_404(Categoria, id=id_categoria)

    if request.method == 'GET':
        serializer = CategoriaSerializer(categoria)
        return Response(serializer.data)
    
    elif request.method == 'DELETE':
        categoria.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    elif request.method == 'PUT':
        serializer = CategoriaSerializer(categoria, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
# ---------------------------------------------------------------------

def quem_somos(request):
    try:
        integrantes = supabase.table("integrantes").select("*").execute().data
    except Exception:
        integrantes = []
    return render(request, "quem-somos.html", {"integrantes": integrantes})

# ---------------------------------------------------------------------

@user_passes_test(is_administrador)
def integrantes(request):

    resposta = (supabase.table("integrantes") .select("*").execute())

    return render(request, "integrantes.html", {'integrantes':resposta.data})

# ---------------------------------------------------------------------

@user_passes_test(is_administrador)
def addIntegrante(request):
    form = FormIntegrante(request.POST or None)
    if request.method == "POST" and form.is_valid():
        supabase.table("integrantes").insert(form.cleaned_data).execute()
        return redirect("integrantes")

    return render(request, "add-integrante.html", {"form": form})

# ---------------------------------------------------------------------

@user_passes_test(is_administrador)
def editIntegrante(request, id_integrante):
    resposta = supabase.table("integrantes").select("*").eq("id", id_integrante).limit(1).execute()
    integrante = next(iter(resposta.data), None)
    if integrante is None:
        raise Http404("Integrante não encontrado")

    form = FormIntegrante(request.POST or None, initial={
        "nome": integrante.get("nome", ""),
        "cargo": integrante.get("cargo", ""),
        "biografia": integrante.get("biografia", ""),
        "foto_url": integrante.get("foto_url", ""),
    })
    if request.method == "POST" and form.is_valid():
        supabase.table("integrantes").update(form.cleaned_data).eq("id", id_integrante).execute()
        messages.success(request, "Integrante atualizado.")
        return redirect("integrantes")

    return render(request, "edit-integrante.html", {"form": form, "integrante": integrante})

# ---------------------------------------------------------------------

@user_passes_test(is_administrador)
@require_POST
def delIntegrante(request, id_integrante):
    supabase.table("integrantes").delete().eq("id", id_integrante).execute()
    return redirect("integrantes")

# ---------------------------------------------------------------------

def index(request):
    destaques = Servico.objects.filter(ativo=True).exclude(preco=0).select_related('categoria')[:3]
    return render(request, "index.html", {'destaques': destaques})

# ---------------------------------------------------------------------

def servicos(request):
    is_admin = is_administrador(request.user)
    catalogo = Servico.objects.all() if is_admin else Servico.objects.filter(ativo=True).exclude(preco=0)
    catalogo = catalogo.select_related('categoria')
    servicos = catalogo

    busca = request.GET.get('busca', '').strip()[:100]
    if busca:
        servicos = servicos.filter(nome__icontains=busca)

    categorias = Categoria.objects.all() if is_admin else Categoria.objects.filter(ativo=True)
    categoria = request.GET.get('categoria', '')
    if categoria.isdigit():
        servicos = servicos.filter(categoria_id=int(categoria))
    else:
        categoria = ''

    preco = request.GET.get('preco', '')
    if preco == 'baixo':
        servicos = servicos.filter(preco__lte=500)
    elif preco == 'medio':
        servicos = servicos.filter(preco__gt=500, preco__lte=1500)
    elif preco == 'alto':
        servicos = servicos.filter(preco__gt=1500)
    else:
        preco = ''

    ordem = request.GET.get('ordem', 'nome')
    if ordem == 'menor':
        servicos = servicos.order_by('preco', 'nome')
    elif ordem == 'maior':
        servicos = servicos.order_by('-preco', 'nome')
    else:
        ordem = 'nome'
        servicos = servicos.order_by('nome')

    total_catalogo = catalogo.count()
    servicos_ativos = catalogo.filter(ativo=True).count()
    servicos_inativos = catalogo.filter(ativo=False).count() if is_admin else 0
    total_servicos = servicos.count()
    tem_servicos = total_servicos > 0
    mais_barato = servicos.order_by('preco', 'nome').first()
    mais_caro = servicos.order_by('-preco', 'nome').first()
    
    contexto = {
        'servicos': servicos,
        'total_servicos': total_servicos,
        'total_catalogo': total_catalogo,
        'servicos_ativos': servicos_ativos,
        'servicos_inativos': servicos_inativos,
        'tem_servicos': tem_servicos,
        'mais_barato': mais_barato,
        'mais_caro': mais_caro,
        'busca': busca,
        'categorias': categorias,
        'categoria': categoria,
        'preco': preco,
        'ordem': ordem,
        'is_admin': is_admin,
    } 
    
    return render(request, "servicos.html", contexto)

# ---------------------------------------------------------------------

@user_passes_test(is_administrador)
def addServico(request):
    if request.method == 'POST':
        form = FormServico(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('servicos')
    else:
        form = FormServico()

    return render(request, "add-servico.html", {'form': form})

# ---------------------------------------------------------------------

@user_passes_test(is_administrador)
@require_POST
def delServico(request, id_servico):
    servico = get_object_or_404(Servico, id=id_servico)
    servico.delete()
    messages.success(request, "Serviço excluído.")
    return redirect('servicos')

# ---------------------------------------------------------------------

@user_passes_test(is_administrador)
def editServico(request, id_servico):
    servico = get_object_or_404(Servico, id=id_servico)

    if request.method == 'POST':
        form = FormServico(request.POST, request.FILES, instance=servico)
        if form.is_valid():
            form.save()
            return redirect('servicos')
    else:
        form = FormServico(instance=servico)

    return render(request, "edit-servico.html", {'form': form})

# ---------------------------------------------------------------------

def produto(request):
    servicos = Servico.objects.filter(ativo=True).exclude(preco=0)
    try:
        resposta = requests.get('https://fakestoreapi.com/products', timeout=8)
        resposta.raise_for_status()
        produtos_api = resposta.json()
        api_indisponivel = False
    except (requests.RequestException, ValueError):
        produtos_api = []
        api_indisponivel = True

    return render(request, "produtos.html", {
        'servicos': servicos,
        'produtos_api': produtos_api,
        'api_indisponivel': api_indisponivel,
        'is_cliente': is_cliente(request.user),
    })

# ---------------------------------------------------------------------

@user_passes_test(is_cliente)
@require_POST
def comprar_servico(request, id_servico):
    servico = get_object_or_404(Servico, id=id_servico, ativo=True)
    if servico.preco <= 0:
        messages.error(request, "Este serviço não está disponível para compra.")
        return redirect('produtos')

    Pedido.objects.create(
        usuario=request.user,
        servico=servico,
        preco_unitario=servico.preco,
    )
    messages.success(request, f"{servico.nome} foi adicionado aos seus pedidos.")
    return redirect('produtos')

# ---------------------------------------------------------------------

@user_passes_test(is_cliente)
def meus_pedidos(request):
    pedidos = Pedido.objects.filter(usuario=request.user).select_related('servico')
    total = sum((pedido.preco_unitario * pedido.quantidade for pedido in pedidos), start=0)
    return render(request, 'meus-pedidos.html', {'pedidos': pedidos, 'total': total})
# ---------------------------------------------------------------------
