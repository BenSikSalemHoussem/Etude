package com.medianet.cinetrack.data.api;

import com.medianet.cinetrack.data.api.model.TrendingResponse;
import retrofit2.Call;
import retrofit2.http.GET;
import retrofit2.http.Query;

public interface TmdbApiService {

    @GET("trending/movie/week")
    Call<TrendingResponse> getTrendingMovies(@Query("api_key") String apiKey);

    @GET("trending/tv/week")
    Call<TrendingResponse> getTrendingSeries(@Query("api_key") String apiKey);
}
