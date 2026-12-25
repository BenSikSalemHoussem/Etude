from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from .views import add_movie, movie_list, movie_detail, update_movie


urlpatterns = [
    path('', movie_list, name='movie_list'),
    path('movie/<int:pk>/', movie_detail, name='movie_detail'),
    path('movie/add/', add_movie, name='add_movie'),
    path('movie/<int:pk>/edit/', update_movie, name='update_movie'),
    path('movie/news/', movie_list, name='movie_list'),
]

# ma yete7fadhech
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

