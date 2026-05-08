from django.urls import path
from . import views

urlpatterns = [
    path("", views.api_home),

    path("register/", views.register),
    path("login/", views.login),
    path("profile/", views.profile),

    path("tournaments/", views.tournaments),
    path("tournaments/<int:pk>/", views.tournament_detail),

    path("register-tournament/", views.register_tournament),
    path("my-tournaments/", views.my_tournaments),

    path("registrations/", views.registrations),
    path("registrations/<int:pk>/status/", views.update_registration_status),

    path("matches/", views.matches),
    path("matches/<int:pk>/result/", views.update_match_result),

    path("leaderboard/", views.leaderboard),
    path("users/", views.users),
]