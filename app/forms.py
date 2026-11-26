from django import forms
from decimal import Decimal
from .models import Servico

class FormServico(forms.ModelForm):
    nome = forms.CharField(min_length=2, max_length=150, strip=True, widget=forms.TextInput(attrs={
        'maxlength': 150,
    }))
    descricao = forms.CharField(required=False, max_length=2000, widget=forms.Textarea(attrs={
        'rows': 5,
        'maxlength': 2000,
    }))
    preco = forms.DecimalField(
        min_value=Decimal('0.01'),
        max_value=Decimal('99999999.99'),
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'min': '0.01', 'max': '99999999.99', 'step': '0.01'}),
    )

    class Meta:
        model = Servico
        fields = ("nome","descricao","preco","categoria","imagem","ativo" )


class FormIntegrante(forms.Form):
    nome = forms.CharField(label='Nome completo', min_length=2, max_length=100, strip=True, widget=forms.TextInput(attrs={
        'autocomplete': 'name',
        'maxlength': 100,
    }))
    cargo = forms.CharField(label='Cargo', min_length=2, max_length=100, strip=True, widget=forms.TextInput(attrs={
        'maxlength': 100,
    }))
    biografia = forms.CharField(label='Biografia', min_length=5, max_length=2000, strip=True, widget=forms.Textarea(attrs={
        'rows': 5,
        'maxlength': 2000,
    }))
    foto_url = forms.URLField(label='Foto (URL)', required=False, max_length=500, widget=forms.URLInput(attrs={
        'maxlength': 500,
        'placeholder': 'https://exemplo.com/foto.jpg',
    }))