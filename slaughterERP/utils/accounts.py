from typing import Optional

from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Model

from apps.accounts.models import CustomUser


def get_user_by_id(user_id: int) -> Optional[CustomUser]:
    """
    Retrieve a user instance by its primary key (ID).

    Args:
        user_id (int): The primary key of the user.

    Returns:
        Optional[CustomUser]: The user instance if found, otherwise None.

    Notes:
        - This function fails safely by returning None instead of raising exceptions.
        - Designed for service-layer usage where missing users are not exceptional.
    """

    if not user_id:
        return None

    try:
        return CustomUser.objects.get(pk=user_id)
    except CustomUser.DoesNotExist:
        return None
