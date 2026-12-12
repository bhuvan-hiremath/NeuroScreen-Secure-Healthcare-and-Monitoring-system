# modelapp/context_processors.py
from .roles import get_user_role


def user_role(request):
    return {"user_role": get_user_role(request.user)}