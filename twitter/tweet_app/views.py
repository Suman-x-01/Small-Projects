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
from django.views.decorators.http import require_POST
from .models import Tweet, Reply
from .forms import TweetForms, UserRegistrationForms

# Create your views here.


def index(req):
    return render(req, "index.html")


def tweet_list(req):
    tweets = (
        Tweet.objects.select_related("user")
        .prefetch_related("likes", "replies__user")
        .order_by("-createdAt")
    )
    q = req.GET.get("q")
    if q:
        tweets = tweets.filter(text__icontains=q)
    return render(req, "tweet_list.html", {"tweets": tweets})


@login_required
@require_POST
def tweet_like(req, tweet_id):
    tweet = get_object_or_404(Tweet, pk=tweet_id)
    if tweet.likes.filter(pk=req.user.pk).exists():
        tweet.likes.remove(req.user)
    else:
        tweet.likes.add(req.user)
    return redirect(f"{reverse('tweet_list')}#tweet-{tweet.pk}")


@login_required
@require_POST
def tweet_reply(req, tweet_id):
    tweet = get_object_or_404(Tweet, pk=tweet_id)
    text = req.POST.get("text", "").strip()[:240]
    if text:
        Reply.objects.create(tweet=tweet, user=req.user, text=text)
    return redirect(f"{reverse('tweet_list')}#replies-{tweet.pk}")


@login_required
def tweet_created(req):
    if req.method == "POST":
        form = TweetForms(req.POST, req.FILES)
        if form.is_valid():
            tweet = form.save(commit=False)
            tweet.user = req.user
            tweet.save()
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
