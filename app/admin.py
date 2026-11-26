from django.contrib import admin
from .models import Servico, Categoria, Pedido

# Register your models here.
admin.site.register(Categoria)
# admin.site.register(Servico)

@admin.register(Servico)
class ServicoAdmin(admin.ModelAdmin):
    list_display = ["nome", "descricao", "preco", "imagem", "categoria", "ativo"]
    list_filter = ["categoria", "ativo"]
    search_fields = ["nome", "descricao"]
    ordering = ["nome", "preco"]
    list_per_page = 25

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('servico', 'usuario', 'quantidade', 'preco_unitario', 'criado_em')
    list_filter = ('criado_em',)
    search_fields = ('servico__nome', 'usuario__username', 'usuario__email')
    readonly_fields = ('usuario', 'servico', 'preco_unitario', 'quantidade', 'criado_em')




