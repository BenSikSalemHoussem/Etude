package com.medianet.cinetrack.data.repository;

import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;

import com.medianet.cinetrack.data.api.ApiClient;
import com.medianet.cinetrack.data.api.TmdbApiService;
import com.medianet.cinetrack.data.api.model.Movie;
import com.medianet.cinetrack.data.api.model.TrendingResponse;
import com.medianet.cinetrack.utils.Constants;
import com.medianet.cinetrack.utils.UiState;

import java.util.List;
import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class MovieRepository {

    private final TmdbApiService api;

    public MovieRepository() {
        api = ApiClient.getInstance().create(TmdbApiService.class);
    }

    public LiveData<UiState<List<Movie>>> getTrendingMovies() {
        return fetchTrending(api.getTrendingMovies(Constants.TMDB_API_KEY));
    }

    public LiveData<UiState<List<Movie>>> getTrendingSeries() {
        return fetchTrending(api.getTrendingSeries(Constants.TMDB_API_KEY));
    }

    private LiveData<UiState<List<Movie>>> fetchTrending(Call<TrendingResponse> call) {
        MutableLiveData<UiState<List<Movie>>> result = new MutableLiveData<>();
        result.setValue(UiState.loading());

        call.enqueue(new Callback<TrendingResponse>() {
            @Override
            public void onResponse(Call<TrendingResponse> call, Response<TrendingResponse> response) {
                if (response.isSuccessful() && response.body() != null) {
                    result.setValue(UiState.success(response.body().getResults()));
                } else {
                    result.setValue(UiState.error("Erreur serveur : " + response.code()));
                }
            }

            @Override
            public void onFailure(Call<TrendingResponse> call, Throwable t) {
                result.setValue(UiState.error("Pas de connexion internet"));
            }
        });
        return result;
    }
}
