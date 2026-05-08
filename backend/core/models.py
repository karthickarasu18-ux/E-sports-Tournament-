from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ROLE_CHOICES = (
        ("PLAYER", "Player"),
        ("ADMIN", "Admin"),
    )

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="PLAYER")

    username = models.CharField(max_length=150, unique=True)

    def __str__(self):
        return self.email


class Tournament(models.Model):
    STATUS_CHOICES = (
        ("Upcoming", "Upcoming"),
        ("Ongoing", "Ongoing"),
        ("Completed", "Completed"),
    )

    name = models.CharField(max_length=100)
    game = models.CharField(max_length=100)
    max_players = models.PositiveIntegerField()
    start_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Upcoming")
    rules = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def registered_count(self):
        return self.registrations.count()

    def __str__(self):
        return self.name


class Registration(models.Model):
    STATUS_CHOICES = (
        ("Pending", "Pending"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="registrations")
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE, related_name="registrations")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Approved")
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "tournament")

    def __str__(self):
        return f"{self.user.email} - {self.tournament.name}"


class Match(models.Model):
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE, related_name="matches")
    player1 = models.ForeignKey(User, on_delete=models.CASCADE, related_name="player1_matches")
    player2 = models.ForeignKey(User, on_delete=models.CASCADE, related_name="player2_matches")
    player1_score = models.IntegerField(default=0)
    player2_score = models.IntegerField(default=0)
    winner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="wins")
    match_date = models.DateTimeField()
    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.player1.email} vs {self.player2.email}"


class Leaderboard(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE)
    wins = models.IntegerField(default=0)
    points = models.IntegerField(default=0)
    matches_played = models.IntegerField(default=0)

    class Meta:
        unique_together = ("user", "tournament")
        ordering = ["-points", "-wins"]

    def __str__(self):
        return f"{self.user.email} - {self.points}"