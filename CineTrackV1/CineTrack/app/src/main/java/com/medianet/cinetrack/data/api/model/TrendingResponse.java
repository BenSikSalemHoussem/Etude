package com.medianet.cinetrack.data.api.model;

import com.google.gson.annotations.SerializedName;
import java.util.List;

public class TrendingResponse {

    @SerializedName("results")
    private List<Movie> results;

    public List<Movie> getResults() { return results; }
}