from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name= "index"),
    path("add/", views.add, name= "add"),
    path("edit/<int:pk>/", views.edit, name="edit"),
    path("delete/<int:pk>/", views.delete, name="delete"),
    path("delete/<int:pk>/confirm/", views.delete_confirm, name="delete_confirm"),
    # auth
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register, name="register"),
    # collect api (no login required)
    path("collect/", views.collect, name="collect"),

]
