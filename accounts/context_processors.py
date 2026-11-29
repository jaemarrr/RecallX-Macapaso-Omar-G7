from .utils import is_admin


def role(request):
    return {'is_admin_user': request.user.is_authenticated and is_admin(request.user)}