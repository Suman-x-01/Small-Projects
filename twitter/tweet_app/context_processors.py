from .models import Profile


def nav_extras(request):
    if not request.user.is_authenticated:
        return {}
    profile = Profile.objects.filter(user=request.user).first()
    return {
        "nav_photo": profile.photo if profile else None,
        # checked when the page is drawn, so it is already False on the notifications page
        "has_unread": lambda: request.user.notifications.filter(read=False).exists(),
    }