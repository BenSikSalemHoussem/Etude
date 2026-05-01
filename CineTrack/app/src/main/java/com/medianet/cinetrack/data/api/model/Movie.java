package com.medianet.cinetrack.data.api.model;

import com.google.gson.annotations.SerializedName;

import java.util.List;

public class Movie {

    @SerializedName("id")
    private String id;

    @SerializedName("title")
    private String title;

    @SerializedName("image")
    private String image;

    @SerializedName("rating")
    private String rating;

    @SerializedName("year")
    private String year;

    @SerializedName("genre")
    private java.util.List<String> genre;

    @SerializedName("description")
    private String description;

    //@SerializedName("director")
    //private String director;
    //private List<String> director;

    @SerializedName("writers")
    private java.util.List<String> writers;

    @SerializedName("cast")
    private java.util.List<String> cast;

    @SerializedName("trailer")
    private String trailer;

    @SerializedName("imdb_link")
    private String imdbLink;

    public String getId()          { return id; }
    public String getTitle()       { return title; }
    public String getImage()       { return image; }
    public String getRating()      { return rating; }
    public String getYear()        { return year; }
    public String getDescription() { return description; }
    //public String getDirector()    { return director; }
    //public List<String> getDirector()    { return director; }
    public String getTrailer()     { return trailer; }
    public java.util.List<String> getGenre()   { return genre; }
    public java.util.List<String> getCast()    { return cast; }
    public java.util.List<String> getWriters() { return writers; }

    // Compatibilité avec l'adapter existant
    public String getDisplayTitle()    { return title; }
    public String getFullPosterUrl()   { return image; }
    public String getVoteAverageStr()  { return rating != null ? "★ " + rating : ""; }
}