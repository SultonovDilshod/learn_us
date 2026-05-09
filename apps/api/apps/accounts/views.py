from django.utils import timezone
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from apps.common.permissions import IsAdmin

from .models import OTP, OTPKind, Profile, User
from .serializers import (
    ChangePasswordSerializer,
    OTPRequestSerializer,
    OTPVerifySerializer,
    ProfileSerializer,
    RegisterSerializer,
    UserSerializer,
)


def _tokens_for(user: User) -> dict:
    refresh = RefreshToken.for_user(user)
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


class RegisterView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = ser.save()
        return Response(
            {"user": UserSerializer(user).data, "tokens": _tokens_for(user)},
            status=status.HTTP_201_CREATED,
        )


class LoginView(generics.GenericAPIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email", "").strip().lower()
        password = request.data.get("password", "")
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            return Response(
                {"detail": "Email yoki parol noto‘g‘ri."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not user.is_active or not user.check_password(password):
            return Response(
                {"detail": "Email yoki parol noto‘g‘ri."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.last_seen_at = timezone.now()
        user.save(update_fields=["last_seen_at"])
        return Response(
            {
                "user": UserSerializer(user).data,
                "tokens": _tokens_for(user),
                "must_change_password": user.must_change_password,
            }
        )


class MeView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user


class ProfileView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ProfileSerializer

    def get_object(self):
        profile, _ = Profile.objects.get_or_create(user=self.request.user)
        return profile


class ChangePasswordView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ChangePasswordSerializer

    def post(self, request):
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(ser.validated_data["current_password"]):
            return Response(
                {"detail": "Joriy parol noto‘g‘ri."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.set_password(ser.validated_data["new_password"])
        user.must_change_password = False
        user.save(update_fields=["password", "must_change_password"])
        return Response({"detail": "Parol yangilandi."})


class OTPRequestView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = OTPRequestSerializer

    def post(self, request):
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        target = ser.validated_data["target"]
        kind = ser.validated_data["kind"]
        otp = OTP.generate(target=target, kind=kind)
        # In dev we just return the code; in prod a Celery task dispatches it.
        return Response({"sent": True, "debug_code": otp.code})


class OTPVerifyView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = OTPVerifySerializer

    def post(self, request):
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        target = ser.validated_data["target"]
        kind = ser.validated_data["kind"]
        code = ser.validated_data["code"]
        otp = (
            OTP.objects.filter(target=target, kind=kind, consumed_at__isnull=True)
            .order_by("-created_at")
            .first()
        )
        if not otp or not otp.is_valid(code):
            return Response(
                {"detail": "Kod noto‘g‘ri yoki muddati o‘tgan."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        otp.consumed_at = timezone.now()
        otp.save(update_fields=["consumed_at"])
        if kind == OTPKind.EMAIL:
            User.objects.filter(email__iexact=target).update(
                email_verified_at=timezone.now()
            )
        elif kind == OTPKind.PHONE:
            User.objects.filter(phone=target).update(
                phone_verified_at=timezone.now()
            )
        return Response({"verified": True})


class UserAdminViewSet(viewsets.ModelViewSet):
    """Admin-facing CRUD over users."""

    queryset = User.objects.select_related("profile").all()
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]
    search_fields = ("email", "phone", "profile__first_name", "profile__last_name")
    filterset_fields = ("role", "is_active")

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        u = self.get_object()
        u.is_active = False
        u.save(update_fields=["is_active"])
        return Response({"detail": "deactivated"})

    @action(detail=True, methods=["post"])
    def set_role(self, request, pk=None):
        u = self.get_object()
        role = request.data.get("role")
        if role not in {"super_admin", "admin", "moderator", "user"}:
            return Response({"detail": "Invalid role."}, status=400)
        u.role = role
        u.save(update_fields=["role"])
        return Response({"detail": "ok", "role": role})
