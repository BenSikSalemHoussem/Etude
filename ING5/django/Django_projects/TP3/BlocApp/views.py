from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from BlocApp.forms import BlogFrom
from BlocApp.models import BlogPost

class BlogView(ListView):
    model = BlogPost
    context_object_name = 'posts'
    template_name = "Posts/blogView.html"

class BlogCreateWithFields(CreateView):
    model = BlogPost
    fields = ['title', 'content', 'author', 'created_on']
    template_name = "Posts/blogcreate.html"
    success_url = reverse_lazy('Posts:listcreatehtml')

class BlogCreateWithForm(CreateView):
    model = BlogPost
    form_class = BlogFrom
    template_name = "Posts/blogCreateForm.html"
    success_url = reverse_lazy('Posts:listcreatehtml')

class BlogUpdateView(UpdateView):
    model = BlogPost
    fields = ['title', 'author', 'content']
    pk_url_kwarg = 'id'
    template_name = "Posts/blogUpdate.html"
    success_url = reverse_lazy('Posts:listcreatehtml')

class BlogDeleteView(DeleteView):
    model = BlogPost
    pk_url_kwarg = 'id'
    template_name = "Posts/blogdelete.html"
    success_url = reverse_lazy('Posts:listcreatehtml')
