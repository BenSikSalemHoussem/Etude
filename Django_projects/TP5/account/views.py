
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin

class SignUpView(CreateView):
    form_class = UserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/signup.html'

class ProfileViewx(LoginRequiredMixin, TemplateView):
    template_name = 'profile.html'

class ProfileView(PermissionRequiredMixin, LoginRequiredMixin, TemplateView):
    template_name = 'profile.html'
    permission_required = 'auth.view_user'