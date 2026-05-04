
from rest_framework.permissions import IsAuthenticated

import requests as py_requests
from django.conf import settings
from django.contrib.auth.models import User
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken


class GoogleLoginView(APIView):
    def post(self, request):
        google_id_token = request.data.get("id_token")
        access_token = request.data.get("access_token")

        if google_id_token:
            try:
                info = id_token.verify_oauth2_token(
                    google_id_token,
                    google_requests.Request(),
                    settings.GOOGLE_CLIENT_ID
                )
            except Exception as e:
                return Response({"error": f"Invalid id_token: {str(e)}"}, status=401)

        elif access_token:
            google_res = py_requests.get(
                "https://www.googleapis.com/oauth2/v3/userinfo",
                headers={"Authorization": f"Bearer {access_token}"}
            )

            if google_res.status_code != 200:
                return Response({"error": "Invalid Google access token"}, status=401)

            info = google_res.json()

        else:
            return Response({"error": "id_token or access_token required"}, status=400)

        email = info.get("email")
        name = info.get("name", "")
        picture = info.get("picture", "")

        if not email:
            return Response({"error": "Email not found"}, status=400)

        user, created = User.objects.get_or_create(
            username=email,
            defaults={
                "email": email,
                "first_name": name,
            },
        )

        refresh = RefreshToken.for_user(user)

        return Response({
            "message": "Login success",
            "user": {
                "id": user.id,
                "name": user.first_name,
                "email": user.email,
                "picture": picture,
            },
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        })

class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "id": request.user.id,
            "name": request.user.first_name,
            "email": request.user.email,
        })
        
class UserListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        users = User.objects.exclude(id=request.user.id)

        data = []
        for user in users:
            data.append({
                "id": user.id,
                "name": user.first_name or user.username,
                "email": user.email,
            })

        return Response(data)