from django.shortcuts import render, redirect
from .models import Tweet
from .forms import TweetForms
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
# Create your views here.


def index(req):
    return render(req, "index.html")


def tweet_list(req):
    tweets = Tweet.objects.all().order_by("-createdAt")
    return render(req, "tweet_list.html", {"tweets": tweets})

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
