package com.medianet.cinetrack.ui.watchlist;

import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;
import androidx.lifecycle.ViewModel;

import com.medianet.cinetrack.data.api.model.Movie;
import com.medianet.cinetrack.data.firebase.FirestoreRepository;
import com.medianet.cinetrack.utils.UiState;

import java.util.List;

public class WatchlistViewModel extends ViewModel {

    private final FirestoreRepository firestoreRepo = new FirestoreRepository();
    private final MutableLiveData<UiState<List<Movie>>> favoritesState = new MutableLiveData<>();

    public LiveData<UiState<List<Movie>>> getFavoritesState() { return favoritesState; }

    public void loadFavorites() {
        favoritesState.setValue(UiState.loading());
        firestoreRepo.getFavorites(
                movies -> favoritesState.setValue(UiState.success(movies)),
                e -> favoritesState.setValue(UiState.error(e.getMessage()))
        );
    }
}
