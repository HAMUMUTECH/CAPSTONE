from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("signup/", views.signup_view, name="signup"),

    # use our custom login view instead of the built-in one
    path("login/", views.login_view, name="login"),

    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    # profile route
    path("profile/", views.profile_view, name="profile"),
    path("ajax/load-majors/", views.load_majors, name="ajax_load_majors"),
]
