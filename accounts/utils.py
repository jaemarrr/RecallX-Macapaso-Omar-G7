from .models import Profile


def get_profile(user):
    profile, _ = Profile.objects.get_or_create(
        user=user,
        defaults={'role': Profile.ADMIN if user.is_superuser else Profile.STUDENT},
    )
    return profile


def is_admin(user):
    return user.is_authenticated and (user.is_superuser or get_profile(user).role == Profile.ADMIN)