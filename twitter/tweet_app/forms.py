from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Tweet, Profile


class TweetForms(forms.ModelForm):
    class Meta:
        model = Tweet
        fields = ["text", "photo"]


class UserRegistrationForms(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["bio", "photo"]
        widgets = {
            "bio": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "photo": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }