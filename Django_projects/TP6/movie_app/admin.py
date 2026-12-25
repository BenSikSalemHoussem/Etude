from django.contrib import admin
from .models import Movie
#admin.site.register(Movie)


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    # Colonnes visibles dans la liste
    list_display = ("title", "release_year", "new")
    
    # Champs modifiables directement dans la liste
    list_editable = ("new",)
    
    # Champs cliquables pour accéder au détail
    list_display_links = ("title",)
    
    # Champs sur lesquels on peut faire une recherche
    search_fields = ("title", "description")
    
    # Filtres latéraux
    list_filter = ("release_year", "new")
    
    # Pagination
    list_per_page = 10