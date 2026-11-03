from django import forms
from .models import BlogPost


class BlogFrom(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ['title', 'content', 'author', 'created_on']
        widgets = {
            'created_on': forms.DateInput(attrs= {'type': 'date'}),
        }
