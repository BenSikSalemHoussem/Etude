from django.shortcuts import render, get_object_or_404, redirect

from movie_app.models import Movie
from movie_app.Forms import MovieForm

#def movie_list(request):
#    movies = Movie.objects.all()
#    return render(request, 'movie_list.html', {'movies': movies})

def movie_detail(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    return render(request, 'movie_detail.html', {'movie': movie})

def add_movie(request):
    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('movie_list')
    else:
        form = MovieForm()
    return render(request, 'movie_form.html', {'form': form})

def update_movie(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == 'POST':
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            return redirect('movie_detail', pk=movie.pk)
    else:
        form = MovieForm(instance=movie)
    return render(request, 'movie_form.html', {'form': form})


# avec recherche 
def movie_list(request):
    query = request.GET.get('search')
    show_new = request.GET.get('new') == '1'
    movies = Movie.objects.all()
    if query:
        movies = movies.filter(title__contains=query)
    if show_new:
        movies = movies.filter(new=True)

    return render(request, 'movie_list.html', {
        'movies': movies,
        'show_new': show_new,
        'search_query': query
    })
