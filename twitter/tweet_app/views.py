# from django.shortcuts import render, redirect
# from .models import Tweet
# from .forms import TweetForms, UserRegistrationForms
# from django.shortcuts import get_object_or_404
# from django.contrib.auth.decorators import login_required
# from django.contrib.auth import login

# # Create your views here.


# def index(req):
#     return render(req, "index.html")


# def tweet_list(req):
#     tweets = Tweet.objects.all().order_by("-createdAt")
#     return render(req, "tweet_list.html", {"tweets": tweets})


# @login_required
# def tweet_created(req):
#     if req.method == "POST":
#         form = TweetForms(req.POST, req.FILES)
#         if form.is_valid():
#             tweet = form.save(commit=False)
#             tweet.user = req.user
#             tweet.save()
#             return redirect("tweet_list")
#     else:
#         form = TweetForms()
#     return render(req, "tweet_form.html", {"form": form})


# @login_required
# def tweet_edit(req, tweet_id):
#     tweet = get_object_or_404(Tweet, pk=tweet_id, user=req.user)
#     if req.method == "POST":
#         form = TweetForms(req.POST, req.FILES, instance=tweet)
#         if form.is_valid():
#             tweet = form.save(commit=False)
#             tweet.user = req.user
#             tweet.save()
#             return redirect("tweet_list")
#     else:
#         form = TweetForms(instance=tweet)
#     return render(req, "tweet_form.html", {"form": form})


# @login_required
# def tweet_delete(req, tweet_id):
#     tweet = get_object_or_404(Tweet, pk=tweet_id, user=req.user)
#     if req.method == "POST":
#         tweet.delete()
#         return redirect("tweet_list")
#     return render(req, "tweet_confirm_delete.html", {"tweet": tweet})


# def register(req):
#     if req.method == "POST":
#         form = UserRegistrationForms(req.POST)
#         if form.is_valid():
#             user = form.save(commit=False)
#             user.set_password(form.cleaned_data["password1"])
#             user.save()
#             login(req, user)
#             return redirect("tweet_list")
#     else:
#         form = UserRegistrationForms()
#     return render(req, "registration/register.html", {"form": form})
from django.shortcuts import render, redirect
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.urls import reverse
from django.contrib.auth.models import User
from django.db.models import Q
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from .models import Tweet, Reply, Profile, PollOption, Notification
from .forms import TweetForms, UserRegistrationForms, ProfileForm

# Create your views here.


def index(req):
    return render(req, "index.html")


def about(req):
    return render(req, "about.html")


def feed(req, tweets):
    tweets = (
        tweets.select_related("user")
        .prefetch_related("likes", "replies__user", "retweets", "bookmarks", "options__votes")
        .order_by("-createdAt")
    )
    return Paginator(tweets, 20).get_page(req.GET.get("page"))


def notify(user, actor, verb, tweet=None):
    if user != actor:
        Notification.objects.get_or_create(user=user, actor=actor, verb=verb, tweet=tweet, read=False)


def back(req, anchor):
    url = req.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(url, allowed_hosts={req.get_host()}):
        url = reverse("tweet_list")
    return redirect(f"{url}#{anchor}")


def tweet_list(req):
    tweets = Tweet.objects.all()
    q = req.GET.get("q", "")
    if q:
        tweets = tweets.filter(text__icontains=q)
    return render(req, "tweet_list.html", {"page_obj": feed(req, tweets), "q": q})


def profile(req, username):
    owner = get_object_or_404(User, username=username)
    info, _ = Profile.objects.get_or_create(user=owner)
    form = None
    if req.user == owner:
        form = ProfileForm(req.POST or None, req.FILES or None, instance=info)
        if req.method == "POST" and form.is_valid():
            form.save()
            return redirect("profile", username=owner.username)
    page = feed(req, Tweet.objects.filter(Q(user=owner) | Q(retweets=owner)).distinct())
    return render(req, "profile.html", {"owner": owner, "info": info, "form": form, "page_obj": page})


@login_required
@require_POST
def tweet_like(req, tweet_id):
    tweet = get_object_or_404(Tweet, pk=tweet_id)
    liked = not tweet.likes.filter(pk=req.user.pk).exists()
    if liked:
        tweet.likes.add(req.user)
        notify(tweet.user, req.user, "liked your tweet", tweet)
    else:
        tweet.likes.remove(req.user)
    if req.headers.get("x-requested-with") == "fetch":
        return JsonResponse({"liked": liked, "count": tweet.likes.count()})
    return back(req, f"tweet-{tweet.pk}")


@login_required
@require_POST
def tweet_reply(req, tweet_id):
    tweet = get_object_or_404(Tweet, pk=tweet_id)
    text = req.POST.get("text", "").strip()[:240]
    if text:
        Reply.objects.create(tweet=tweet, user=req.user, text=text)
        if tweet.user != req.user:
            Notification.objects.create(user=tweet.user, actor=req.user, verb="replied to your tweet", tweet=tweet)
    return back(req, f"replies-{tweet.pk}")


@login_required
@require_POST
def reply_delete(req, reply_id):
    reply = get_object_or_404(Reply, pk=reply_id, user=req.user)
    tweet_id = reply.tweet_id
    reply.delete()
    return back(req, f"replies-{tweet_id}")


@login_required
def tweet_created(req):
    if req.method == "POST":
        form = TweetForms(req.POST, req.FILES)
        if form.is_valid():
            tweet = form.save(commit=False)
            tweet.user = req.user
            tweet.save()
            options = [o.strip()[:50] for o in req.POST.getlist("option") if o.strip()]
            if len(options) >= 2:
                for option in options[:4]:
                    PollOption.objects.create(tweet=tweet, text=option)
            return redirect("tweet_list")
    else:
        form = TweetForms()
    return render(req, "tweet_form.html", {"form": form})


@login_required
def tweet_edit(req, tweet_id):
    tweet = get_object_or_404(Tweet, pk=tweet_id, user=req.user)
    if req.method == "POST":
        form = TweetForms(req.POST, req.FILES, instance=tweet)
        if form.is_valid():
            tweet = form.save(commit=False)
            tweet.user = req.user
            tweet.save()
            return redirect("tweet_list")
    else:
        form = TweetForms(instance=tweet)
    return render(req, "tweet_form.html", {"form": form})


@login_required
def tweet_delete(req, tweet_id):
    tweet = get_object_or_404(Tweet, pk=tweet_id, user=req.user)
    if req.method == "POST":
        tweet.delete()
        return redirect("tweet_list")
    return render(req, "tweet_confirm_delete.html", {"tweet": tweet})


def register(req):
    if req.method == "POST":
        form = UserRegistrationForms(req.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password1"])
            user.save()
            login(req, user)
            return redirect("tweet_list")
    else:
        form = UserRegistrationForms()
    return render(req, "registration/register.html", {"form": form})


@login_required
@require_POST
def toggle_follow(req, username):
    owner = get_object_or_404(User, username=username)
    if owner != req.user:
        info, _ = Profile.objects.get_or_create(user=owner)
        if info.followers.filter(pk=req.user.pk).exists():
            info.followers.remove(req.user)
        else:
            info.followers.add(req.user)
            notify(owner, req.user, "started following you")
    return redirect("profile", username=owner.username)


def people(req, username, kind):
    owner = get_object_or_404(User, username=username)
    if kind == "followers":
        users = User.objects.filter(following__user=owner)
    else:
        users = User.objects.filter(profile__followers=owner)
    return render(req, "people.html", {"owner": owner, "title": kind.title(), "users": users})


@login_required
@require_POST
def tweet_toggle(req, tweet_id, field):
    tweet = get_object_or_404(Tweet, pk=tweet_id)
    users = getattr(tweet, field)
    if users.filter(pk=req.user.pk).exists():
        users.remove(req.user)
    else:
        users.add(req.user)
        if field == "retweets":
            notify(tweet.user, req.user, "retweeted your tweet", tweet)
    return back(req, f"tweet-{tweet.pk}")


@login_required
@require_POST
def poll_vote(req, option_id):
    option = get_object_or_404(PollOption, pk=option_id)
    for other in option.tweet.options.all():
        other.votes.remove(req.user)
    option.votes.add(req.user)
    return back(req, f"tweet-{option.tweet_id}")


@login_required
def bookmarks(req):
    page = feed(req, Tweet.objects.filter(bookmarks=req.user))
    return render(req, "bookmarks.html", {"page_obj": page})


@login_required
def notifications(req):
    items = list(req.user.notifications.select_related("actor", "tweet")[:50])
    req.user.notifications.filter(read=False).update(read=True)
    return render(req, "notifications.html", {"items": items})

def contact(req):
    return render(req, "contact.html")


@login_required
@require_POST
def notification_delete(req, notification_id):
    get_object_or_404(Notification, pk=notification_id, user=req.user).delete()
    return redirect("notifications")