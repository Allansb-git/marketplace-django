from django.contrib.auth.backends import ModelBackend

from .authz import is_administrador


class PerfilAdminBackend(ModelBackend):
    def has_perm(self, user_obj, perm, obj=None):
        if is_administrador(user_obj):
            return True
        return super().has_perm(user_obj, perm, obj)

    def has_module_perms(self, user_obj, app_label):
        if is_administrador(user_obj):
            return True
        return super().has_module_perms(user_obj, app_label)