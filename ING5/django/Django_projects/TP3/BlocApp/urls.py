from django.contrib import admin
from django.urls import path

from BlocApp.views import BlogCreateWithFields, BlogCreateWithForm, BlogDeleteView, BlogUpdateView, BlogView

app_name = "Posts"

urlpatterns = [
    path('blogapp/', BlogView.as_view(), name="listhtml"),
    path('create/', BlogCreateWithFields.as_view(), name="listcreatehtml"),
    path('createform/', BlogCreateWithForm.as_view(), name="listcreateformhtml"),
    path('update/<int:id>', BlogUpdateView.as_view(), name="listcreateformhtml"),
    path('delete/<int:id>', BlogDeleteView.as_view(), name="listdeleteformhtml")
]