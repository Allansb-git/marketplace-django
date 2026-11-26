# contato/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('contato/', views.novo_contato, name='novo_contato'),
    path('contatos/', views.gerenciar_contatos, name='gerenciar_contatos'),
    path('contatos/<int:id_contato>/excluir/', views.excluir_contato, name='excluir_contato'),
]