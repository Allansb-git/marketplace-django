from django import forms
from django.core.exceptions import ValidationError
import re

from .models import Contato

class ContatoForm(forms.ModelForm):
    nome = forms.CharField(min_length=2, max_length=100, strip=True, widget=forms.TextInput(attrs={
        'autocomplete': 'name',
        'maxlength': 100,
    }))
    email = forms.EmailField(max_length=254, widget=forms.EmailInput(attrs={
        'autocomplete': 'email',
        'maxlength': 254,
    }))
    telefone = forms.CharField(required=False, max_length=15, widget=forms.TextInput(attrs={
        'type': 'tel',
        'inputmode': 'tel',
        'autocomplete': 'tel-national',
        'placeholder': '(11) 99999-9999',
        'maxlength': 15,
        'pattern': r'\([0-9]{2}\) [0-9]{4,5}-[0-9]{4}',
        'data-phone-mask': 'br',
    }))
    mensagem = forms.CharField(max_length=2000, widget=forms.Textarea(attrs={
        'rows': 6,
        'maxlength': 2000,
    }))

    class Meta:
        model = Contato
        fields = ['nome', 'email', 'telefone', 'mensagem']

    def clean_email(self):
        return self.cleaned_data['email'].strip().lower()

    def clean_telefone(self):
        telefone = self.cleaned_data.get('telefone', '')
        if re.search(r'[^0-9\s()+-]', telefone):
            raise ValidationError('Use apenas números, espaços, parênteses, hífen ou sinal de mais.')
        digitos = re.sub(r'\D', '', telefone)
        if not digitos:
            return ''
        if len(digitos) not in (10, 11):
            raise ValidationError('Informe um telefone com DDD e 10 ou 11 dígitos.')

        ddd, numero = digitos[:2], digitos[2:]
        if ddd.startswith('0'):
            raise ValidationError('Informe um DDD válido.')
        if len(numero) == 9:
            return f'({ddd}) {numero[:5]}-{numero[5:]}'
        return f'({ddd}) {numero[:4]}-{numero[4:]}'