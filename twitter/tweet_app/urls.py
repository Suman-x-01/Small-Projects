from django.urls import path
from . import views

urlpatterns = [
    # path('admin/', admin.site.urls),
    path("", views.tweet_list, name="tweet_list"),
    path("create/", views.tweet_created, name="tweet_create"),
    path("<int:tweet_id>/edit/", views.tweet_edit, name="tweet_edit"),
    path("<int:tweet_id>/delete/", views.tweet_delete, name="tweet_delete"),
    path("<int:tweet_id>/like/", views.tweet_like, name="tweet_like"),
    path("<int:tweet_id>/reply/", views.tweet_reply, name="tweet_reply"),
    path("reply/<int:reply_id>/delete/", views.reply_delete, name="reply_delete"),
    path("profile/<str:username>/", views.profile, name="profile"),
    path("about/", views.about, name="about"),
    path("profile/<str:username>/follow/", views.toggle_follow, name="toggle_follow"),
    path("profile/<str:username>/followers/", views.people, {"kind": "followers"}, name="followers"),
    path("profile/<str:username>/following/", views.people, {"kind": "following"}, name="following"),
    path("<int:tweet_id>/retweet/", views.tweet_toggle, {"field": "retweets"}, name="retweet"),
    path("<int:tweet_id>/bookmark/", views.tweet_toggle, {"field": "bookmarks"}, name="bookmark"),
    path("poll/<int:option_id>/vote/", views.poll_vote, name="poll_vote"),
    path("bookmarks/", views.bookmarks, name="bookmarks"),
    path("notifications/", views.notifications, name="notifications"),
    path("register/", views.register, name="register"),
    path("contact/", views.contact, name="contact"),
    path("notifications/<int:notification_id>/delete/", views.notification_delete, name="notification_delete"),
]