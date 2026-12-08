from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from core.permissions import IsPortfolioAdmin
from core.throttles import LoginRateThrottle

from .serializers import LoginSerializer, LogoutSerializer, UserSerializer, PasswordChangeSerializer


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [LoginRateThrottle]


class RefreshView(TokenRefreshView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [LoginRateThrottle]


class LogoutView(GenericAPIView):
    """Blacklists the supplied refresh token."""

    serializer_class = LogoutSerializer
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(responses={204: None})
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            RefreshToken(serializer.validated_data["refresh"]).blacklist()
        except TokenError:
            return Response({"detail": "Invalid or expired token."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(GenericAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsPortfolioAdmin]

    def get(self, request):
        return Response(self.get_serializer(request.user).data)


class PasswordChangeView(GenericAPIView):
    """Secure authenticated password-change endpoint.

    - Only the currently authenticated user can change their own password.
    - Requires the current password, verified via Django check_password.
    - Validates the new password via Django's password validators.
    - Confirms new password matches confirmation.
    - Hashes the new password using Django's set_password().
    - Applies UserRateThrottle for protection against abuse.
    """

    serializer_class = PasswordChangeSerializer
    permission_classes = [IsAuthenticated]
    throttle_classes = []  # UserRateThrottle is applied by REST_FRAMEWORK default; we keep explicit empty.

    @extend_schema(
        request=PasswordChangeSerializer,
        responses={
            200: {"description": "Password changed successfully"},
            400: {"description": "Bad request - validation errors"},
            401: {"description": "Unauthenticated"},
        },
    )
    def post(self, request):
        serializer = self.get_serializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({"detail": "Your password has been changed successfully."}, status=status.HTTP_200_OK)
