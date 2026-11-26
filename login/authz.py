from .models import Perfil


def is_administrador(user):
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    try:
        return user.perfil.tipo_usuario == 'administrador'
    except Perfil.DoesNotExist:
        return False


def is_cliente(user):
    if not user.is_authenticated or is_administrador(user):
        return False
    try:
        return user.perfil.tipo_usuario == 'cliente'
    except Perfil.DoesNotExist:
        return False