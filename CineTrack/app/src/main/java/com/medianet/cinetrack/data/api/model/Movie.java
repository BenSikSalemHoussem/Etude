package com.medianet.cinetrack.data.api.model;

import com.google.gson.annotations.SerializedName;


public class Movie {

    @SerializedName("id")
    private int id;

    @SerializedName("title")
    private String title;

    @SerializedName("name") // pour les séries
    private String name;

    @SerializedName("poster_path")
    private String posterPath;

    @SerializedName("vote_average")
    private double voteAverage;

    @SerializedName("release_date")
    private String releaseDate;

    @SerializedName("first_air_date")
    private String firstAirDate;

    @SerializedName("media_type")
    private String mediaType;

    public int getId() { return id; }

    public String getDisplayTitle() {
        return title != null ? title : name;
    }

    public String getPosterPath() { return posterPath; }

    public String getFullPosterUrl() {
        return "https://image.tmdb.org/t/p/w500" + posterPath;
    }

    public double getVoteAverage() { return voteAverage; }

    public String getYear() {
        String date = releaseDate != null ? releaseDate : firstAirDate;
        if (date != null && date.length() >= 4) return date.substring(0, 4);
        return "";
    }

    public String getMediaType() { return mediaType; }
}