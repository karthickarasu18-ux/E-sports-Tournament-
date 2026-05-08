from django.db.models import Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, Tournament, Registration, Match, Leaderboard
from .serializers import (
    RegisterSerializer,
    UserSerializer,
    TournamentSerializer,
    RegistrationSerializer,
    MatchSerializer,
    LeaderboardSerializer,
)


def is_admin(user):
    return user.role == "ADMIN"


@api_view(["GET"])
@permission_classes([AllowAny])
def api_home(request):
    return Response({
        "message": "eSports Tournament API is running",
        "endpoints": {
            "register": "/api/register/",
            "login": "/api/login/",
            "profile": "/api/profile/",
            "tournaments": "/api/tournaments/",
            "register_tournament": "/api/register-tournament/",
            "my_tournaments": "/api/my-tournaments/",
            "registrations": "/api/registrations/",
            "matches": "/api/matches/",
            "leaderboard": "/api/leaderboard/",
            "users": "/api/users/",
        }
    })


@api_view(["GET", "POST"])
@permission_classes([AllowAny])
def register(request):
    if request.method == "GET":
        return Response({
            "message": "Use POST method to register user",
            "example": {
                "name": "Admin",
                "username": "admin",
                "email": "admin@gmail.com",
                "password": "admin123",
                "role": "ADMIN"
            }
        })

    serializer = RegisterSerializer(data=request.data)

    if serializer.is_valid():
        user = serializer.save()
        return Response({
            "message": "User registered successfully",
            "user": UserSerializer(user).data
        }, status=201)

    return Response(serializer.errors, status=400)


@api_view(["GET", "POST"])
@permission_classes([AllowAny])
def login(request):
    if request.method == "GET":
        return Response({
            "message": "Use POST method to login",
            "example": {
                "email": "admin@gmail.com",
                "password": "admin123"
            }
        })

    email = request.data.get("email")
    password = request.data.get("password")

    if not email or not password:
        return Response({
            "error": "Email and password are required"
        }, status=400)

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({
            "error": "Invalid email or password"
        }, status=401)

    if not user.check_password(password):
        return Response({
            "error": "Invalid email or password"
        }, status=401)

    refresh = RefreshToken.for_user(user)

    return Response({
        "message": "Login successful",
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": UserSerializer(user).data
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def profile(request):
    return Response(UserSerializer(request.user).data)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def tournaments(request):
    if request.method == "GET":
        search = request.GET.get("search", "")
        game = request.GET.get("game", "")
        status_filter = request.GET.get("status", "")
        sort = request.GET.get("sort", "")

        data = Tournament.objects.all()

        if search:
            data = data.filter(
                Q(name__icontains=search) |
                Q(game__icontains=search)
            )

        if game:
            data = data.filter(game__icontains=game)

        if status_filter:
            data = data.filter(status=status_filter)

        if sort == "latest":
            data = data.order_by("-created_at")
        elif sort == "upcoming":
            data = data.order_by("start_date")

        serializer = TournamentSerializer(data, many=True)
        return Response(serializer.data)

    if request.method == "POST":
        if not is_admin(request.user):
            return Response({
                "error": "Only admin can create tournament"
            }, status=403)

        serializer = TournamentSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)

        return Response(serializer.errors, status=400)


@api_view(["GET", "PUT", "DELETE"])
@permission_classes([IsAuthenticated])
def tournament_detail(request, pk):
    try:
        tournament = Tournament.objects.get(id=pk)
    except Tournament.DoesNotExist:
        return Response({
            "error": "Tournament not found"
        }, status=404)

    if request.method == "GET":
        return Response(TournamentSerializer(tournament).data)

    if not is_admin(request.user):
        return Response({
            "error": "Only admin allowed"
        }, status=403)

    if request.method == "PUT":
        serializer = TournamentSerializer(tournament, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=400)

    if request.method == "DELETE":
        tournament.delete()
        return Response({
            "message": "Tournament deleted successfully"
        })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def register_tournament(request):
    tournament_id = request.data.get("tournament_id")

    if not tournament_id:
        return Response({
            "error": "tournament_id is required"
        }, status=400)

    try:
        tournament = Tournament.objects.get(id=tournament_id)
    except Tournament.DoesNotExist:
        return Response({
            "error": "Tournament not found"
        }, status=404)

    if Registration.objects.filter(
        user=request.user,
        tournament=tournament
    ).exists():
        return Response({
            "error": "Already registered for this tournament"
        }, status=400)

    if tournament.registrations.count() >= tournament.max_players:
        return Response({
            "error": "Tournament player limit reached"
        }, status=400)

    registration = Registration.objects.create(
        user=request.user,
        tournament=tournament,
        status="Approved"
    )

    Leaderboard.objects.get_or_create(
        user=request.user,
        tournament=tournament
    )

    return Response({
        "message": "Registered successfully",
        "registration": RegistrationSerializer(registration).data
    }, status=201)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_tournaments(request):
    registrations = Registration.objects.filter(user=request.user)
    return Response(RegistrationSerializer(registrations, many=True).data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def registrations(request):
    if not is_admin(request.user):
        return Response({
            "error": "Only admin allowed"
        }, status=403)

    data = Registration.objects.all()
    return Response(RegistrationSerializer(data, many=True).data)


@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def update_registration_status(request, pk):
    if not is_admin(request.user):
        return Response({
            "error": "Only admin allowed"
        }, status=403)

    try:
        registration = Registration.objects.get(id=pk)
    except Registration.DoesNotExist:
        return Response({
            "error": "Registration not found"
        }, status=404)

    new_status = request.data.get("status")

    if new_status not in ["Pending", "Approved", "Rejected"]:
        return Response({
            "error": "Status must be Pending, Approved, or Rejected"
        }, status=400)

    registration.status = new_status
    registration.save()

    return Response(RegistrationSerializer(registration).data)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def matches(request):
    if request.method == "GET":
        if is_admin(request.user):
            data = Match.objects.all()
        else:
            data = Match.objects.filter(
                Q(player1=request.user) |
                Q(player2=request.user)
            )

        return Response(MatchSerializer(data, many=True).data)

    if request.method == "POST":
        if not is_admin(request.user):
            return Response({
                "error": "Only admin can create matches"
            }, status=403)

        tournament_id = request.data.get("tournament")
        player1_id = request.data.get("player1")
        player2_id = request.data.get("player2")

        if not tournament_id or not player1_id or not player2_id:
            return Response({
                "error": "tournament, player1, and player2 are required"
            }, status=400)

        if str(player1_id) == str(player2_id):
            return Response({
                "error": "Player 1 and Player 2 cannot be same"
            }, status=400)

        try:
            tournament = Tournament.objects.get(id=tournament_id)
        except Tournament.DoesNotExist:
            return Response({
                "error": "Tournament not found"
            }, status=404)

        if not Registration.objects.filter(
            user_id=player1_id,
            tournament=tournament
        ).exists():
            return Response({
                "error": "Player 1 is not registered for this tournament"
            }, status=400)

        if not Registration.objects.filter(
            user_id=player2_id,
            tournament=tournament
        ).exists():
            return Response({
                "error": "Player 2 is not registered for this tournament"
            }, status=400)

        serializer = MatchSerializer(data=request.data)

        if serializer.is_valid():
            match = serializer.save()
            return Response(MatchSerializer(match).data, status=201)

        return Response(serializer.errors, status=400)


@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def update_match_result(request, pk):
    if not is_admin(request.user):
        return Response({
            "error": "Only admin allowed"
        }, status=403)

    try:
        match = Match.objects.get(id=pk)
    except Match.DoesNotExist:
        return Response({
            "error": "Match not found"
        }, status=404)

    try:
        p1_score = int(request.data.get("player1_score"))
        p2_score = int(request.data.get("player2_score"))
    except (TypeError, ValueError):
        return Response({
            "error": "player1_score and player2_score must be numbers"
        }, status=400)

    winner_id = request.data.get("winner")

    if p1_score == p2_score:
        return Response({
            "error": "Scores cannot be equal. Winner required."
        }, status=400)

    if str(match.player1.id) != str(winner_id) and str(match.player2.id) != str(winner_id):
        return Response({
            "error": "Winner must be player1 or player2"
        }, status=400)

    try:
        winner = User.objects.get(id=winner_id)
    except User.DoesNotExist:
        return Response({
            "error": "Winner not found"
        }, status=404)

    match.player1_score = p1_score
    match.player2_score = p2_score
    match.winner = winner
    match.is_completed = True
    match.save()

    for player in [match.player1, match.player2]:
        board, created = Leaderboard.objects.get_or_create(
            user=player,
            tournament=match.tournament
        )

        board.matches_played += 1

        if player == winner:
            board.wins += 1
            board.points += 3

        board.save()

    return Response({
        "message": "Match result updated successfully",
        "match": MatchSerializer(match).data
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def leaderboard(request):
    tournament_id = request.GET.get("tournament_id")

    data = Leaderboard.objects.all()

    if tournament_id:
        data = data.filter(tournament_id=tournament_id)

    data = data.order_by("-points", "-wins", "matches_played")

    return Response(LeaderboardSerializer(data, many=True).data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def users(request):
    if not is_admin(request.user):
        return Response({
            "error": "Only admin allowed"
        }, status=403)

    data = User.objects.all()
    return Response(UserSerializer(data, many=True).data)