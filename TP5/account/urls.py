from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView, PasswordChangeDoneView
from django.urls import include, path
from django.views.generic import TemplateView

from account.views import SignUpView, ProfileView

urlpatterns = [
    path('signup/', SignUpView.as_view(), name = 'signup'),
    path('', TemplateView.as_view(template_name='home.html'), name = 'home'),
    path('login/', LoginView.as_view(template_name='registration/login.html'), name = 'login'),
    path('logout/', LogoutView.as_view(), name = 'logout'),
    path('change-password/', PasswordChangeView.as_view(template_name='registration/change_password.html'), name = 'password_change'),
    path('change-password/', PasswordChangeDoneView.as_view(template_name='registration/change_password_done.html'), name = 'password_change_done'),
    path('profile/', ProfileView.as_view(), name = 'profile'),
]
