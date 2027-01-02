# from django.db import models
# from django.contrib.auth.models import User

# # Create your models here.
# class Tweet(models.Model):
#     user=models.ForeignKey(User,on_delete=models.CASCADE)
#     text=models.TextField(max_length=240)
#     photo=models.ImageField(upload_to='photos/', blank=True, null=True)
#     createdAt=models.DateTimeField(auto_now_add=True)
#     updatedAt =models.DateTimeField(auto_now =True)


#     def __self__(self):
#         return f'{self.user.username} - {self.text[:10]}'
    
from django.db import models
from django.contrib.auth.models import User


# Create your models here.
class Tweet(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField(max_length=240)
    photo = models.ImageField(upload_to='photos/', blank=True, null=True)
    likes = models.ManyToManyField(User, related_name='liked_tweets', blank=True)
    createdAt = models.DateTimeField(auto_now_add=True)
    updatedAt = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.user.username} - {self.text[:10]}'


class Reply(models.Model):
    tweet = models.ForeignKey(Tweet, on_delete=models.CASCADE, related_name='replies')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.CharField(max_length=240)
    createdAt = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['createdAt']

    def __str__(self):
        return f'{self.user.username} - {self.text[:10]}'