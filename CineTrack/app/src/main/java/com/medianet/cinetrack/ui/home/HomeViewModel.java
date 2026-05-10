package com.medianet.cinetrack.ui.home;

import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;
import androidx.lifecycle.ViewModel;

import com.medianet.cinetrack.data.api.model.Movie;
import com.medianet.cinetrack.data.repository.MovieRepository;
import com.medianet.cinetrack.utils.UiState;

import java.util.List;

public class HomeViewModel extends ViewModel {

    private final MovieRepository repository = new MovieRepository();

    private final MutableLiveData<UiState<List<Movie>>> moviesState = new MutableLiveData<>();
    //private final MutableLiveData<UiState<List<Movie>>> allMoviesState = new MutableLiveData<>();
    private final MutableLiveData<UiState<List<Movie>>> seriesState = new MutableLiveData<>();

    public LiveData<UiState<List<Movie>>> getMoviesState() { return moviesState; }
    public LiveData<UiState<List<Movie>>> getSeriesState() { return seriesState; }

    /*public void loadAll() {
        repository.getTop100Movies().observeForever(s -> moviesState.setValue(s));
        //repository.getTrendingSeries().observeForever(s -> seriesState.setValue(s));
    }

    // Appelé depuis MovieListFragment — top 100
    public void loadAll() {
        if (allMoviesState.getValue() != null &&
                allMoviesState.getValue().status == UiState.Status.SUCCESS) {
            return; // déjà chargé
        }
        repository.getTop100Movies().observeForever(state ->
                allMoviesState.setValue(state));
    }*/

    public void loadAllMostPopular() {
        repository.getTop100Movies().observeForever(state -> {
            if (state.status == UiState.Status.SUCCESS && state.data != null) {
                // Limiter à 20 films
                List<Movie> top20 = state.data.subList(0, Math.min(20, state.data.size()));
                moviesState.setValue(UiState.success(top20));
            } else {
                moviesState.setValue(state);
            }
        });
    }

}
