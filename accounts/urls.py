from django.urls import path
from .views import GoogleLoginView, ProfileView, UserListView

urlpatterns = [
    path("google/", GoogleLoginView.as_view()),
    path("profile/", ProfileView.as_view()),
     path("users/", UserListView.as_view()),
]