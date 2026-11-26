from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class CadastroForm(UserCreationForm):
    email = forms.EmailField(label='E-mail', required=True, max_length=254, widget=forms.EmailInput(attrs={
        'autocomplete': 'email',
        'maxlength': 254,
    }))

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Já existe uma conta cadastrada com este e-mail.')
        return email

    class Meta:
        model = User
        fields = ['username','email','password1','password2']

        labels = {
            'username':'Nome de usuario',
        }


class PerfilForm(forms.Form):
    nome = forms.CharField(label='Nome', max_length=150, strip=True, widget=forms.TextInput(attrs={
        'autocomplete': 'given-name',
        'maxlength': 150,
    }))
    sobrenome = forms.CharField(label='Sobrenome', max_length=150, required=False, strip=True, widget=forms.TextInput(attrs={
        'autocomplete': 'family-name',
        'maxlength': 150,
    }))
    email = forms.EmailField(label='E-mail', max_length=254, widget=forms.EmailInput(attrs={
        'autocomplete': 'email',
        'maxlength': 254,
    }))

    def __init__(self, *args, user, **kwargs):
        self.user = user
        kwargs.setdefault('initial', {
            'nome': user.first_name,
            'sobrenome': user.last_name,
            'email': user.email,
        })
        super().__init__(*args, **kwargs)

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.user.pk).exists():
            raise forms.ValidationError('Este e-mail já está sendo usado por outra conta.')
        return email

    def save(self):
        self.user.first_name = self.cleaned_data['nome']
        self.user.last_name = self.cleaned_data['sobrenome']
        self.user.email = self.cleaned_data['email']
        self.user.save(update_fields=['first_name', 'last_name', 'email'])
        return self.user