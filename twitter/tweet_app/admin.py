from django.contrib import admin
from .models import Tweet, Reply, Profile

# Register your models here.
admin.site.register(Tweet)
admin.site.register(Reply)
admin.site.register(Profile)
