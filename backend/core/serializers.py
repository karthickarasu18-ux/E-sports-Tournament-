from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Tournament, Registration, Match, Leaderboard


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["id", "name", "username", "email", "password", "role"]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "name", "username", "email", "role"]


class TournamentSerializer(serializers.ModelSerializer):
    registered_count = serializers.SerializerMethodField()

    class Meta:
        model = Tournament
        fields = "__all__"

    def get_registered_count(self, obj):
        return obj.registrations.count()


class RegistrationSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.name", read_only=True)
    user_email = serializers.CharField(source="user.email", read_only=True)
    tournament_name = serializers.CharField(source="tournament.name", read_only=True)
    game = serializers.CharField(source="tournament.game", read_only=True)

    class Meta:
        model = Registration
        fields = "__all__"


class MatchSerializer(serializers.ModelSerializer):
    player1_name = serializers.CharField(source="player1.name", read_only=True)
    player2_name = serializers.CharField(source="player2.name", read_only=True)
    winner_name = serializers.CharField(source="winner.name", read_only=True)
    tournament_name = serializers.CharField(source="tournament.name", read_only=True)

    class Meta:
        model = Match
        fields = "__all__"


class LeaderboardSerializer(serializers.ModelSerializer):
    player_name = serializers.CharField(source="user.name", read_only=True)
    email = serializers.CharField(source="user.email", read_only=True)
    tournament_name = serializers.CharField(source="tournament.name", read_only=True)

    class Meta:
        model = Leaderboard
        fields = "__all__"