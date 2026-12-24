from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "blogs"

urlpatterns = [
    path("", views.home, name="home"),
    path("posts/new/", views.new_post, name="new_post"),
    path("posts/<int:post_id>/", views.post_detail, name="post_detail"),
    path("posts/<int:post_id>/edit/", views.edit_post, name="edit_post"),
    path("register/", views.register, name="register"),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="registration/login.html"),
        name="login",
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),
]
