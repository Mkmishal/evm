from django.db import models

class Candidates(models.Model):
    Candidate = models.CharField(max_length=50, null=True) # Increased to 50
    Post = models.CharField(max_length=200, null=True)
    Symbol = models.ImageField(upload_to='symbols/', null=True, blank=True)
    Votes = models.IntegerField(default=0, null=True) # Default to 0

class displaystate(models.Model):
    # -1 means locked/success screen. 0 means the first post, 1 means second, etc.
    current_post_index = models.IntegerField(default=-1)

class VoteState(models.Model):
    current_candidate = models.ForeignKey(Candidates, null=True, on_delete=models.SET_NULL)
    updated_at = models.DateTimeField(auto_now=True)