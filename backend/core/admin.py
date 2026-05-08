from django.contrib import admin
from .models import User, Tournament, Registration, Match, Leaderboard

admin.site.register(User)
admin.site.register(Tournament)
admin.site.register(Registration)
admin.site.register(Match)
admin.site.register(Leaderboard)