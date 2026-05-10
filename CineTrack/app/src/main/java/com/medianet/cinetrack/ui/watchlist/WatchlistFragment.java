package com.medianet.cinetrack.ui.watchlist;

import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;
import android.widget.Toast;

import androidx.fragment.app.Fragment;
import androidx.lifecycle.ViewModelProvider;
import androidx.navigation.Navigation;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;

import com.airbnb.lottie.LottieAnimationView;
import com.medianet.cinetrack.R;
import com.medianet.cinetrack.adapter.MovieListAdapter;
import com.medianet.cinetrack.data.firebase.FirestoreRepository;

import java.util.HashSet;

public class WatchlistFragment extends Fragment {

    private WatchlistViewModel viewModel;
    private MovieListAdapter adapter;
    private FirestoreRepository firestoreRepo;

    private RecyclerView recyclerView;
    private LottieAnimationView lottieLoading;
    private View layoutEmpty;
    private TextView textCount;

    @Override
    public View onCreateView(LayoutInflater inflater, ViewGroup container, Bundle savedInstanceState) {
        return inflater.inflate(R.layout.fragment_watchlist, container, false);
    }

    @Override
    public void onViewCreated(View view, Bundle savedInstanceState) {
        recyclerView  = view.findViewById(R.id.recyclerFavorites);
        lottieLoading = view.findViewById(R.id.lottieLoading);
        layoutEmpty   = view.findViewById(R.id.layoutEmpty);
        textCount     = view.findViewById(R.id.textCount);

        firestoreRepo = new FirestoreRepository();
        viewModel = new ViewModelProvider(this).get(WatchlistViewModel.class);

        adapter = new MovieListAdapter(
                movie -> {
                    Bundle args = new Bundle();
                    args.putString("movieId", movie.getId());
                    Navigation.findNavController(view)
                            .navigate(R.id.action_watchlist_to_detail, args);
                },
                (movie, pos) -> firestoreRepo.removeMovieFromFavorites(
                        movie.getId(),
                        unused -> {
                            adapter.removeMovie(movie.getId());
                            updateCount();
                            if (adapter.getMovieCount() == 0) showEmpty();
                            Toast.makeText(getContext(), "Retiré des favoris", Toast.LENGTH_SHORT).show();
                        },
                        e -> Toast.makeText(getContext(), "Erreur : " + e.getMessage(), Toast.LENGTH_SHORT).show()
                )
        );

        recyclerView.setLayoutManager(new LinearLayoutManager(getContext()));
        recyclerView.setAdapter(adapter);

        viewModel.getFavoritesState().observe(getViewLifecycleOwner(), state -> {
            switch (state.status) {
                case LOADING:
                    lottieLoading.setVisibility(View.VISIBLE);
                    recyclerView.setVisibility(View.GONE);
                    layoutEmpty.setVisibility(View.GONE);
                    break;
                case SUCCESS:
                    lottieLoading.setVisibility(View.GONE);
                    if (state.data == null || state.data.isEmpty()) {
                        showEmpty();
                    } else {
                        // All loaded movies are favorites — mark them all
                        HashSet<String> ids = new HashSet<>();
                        for (com.medianet.cinetrack.data.api.model.Movie m : state.data) ids.add(m.getId());
                        adapter.setFavoriteIds(ids);
                        adapter.setMovies(state.data);
                        recyclerView.setVisibility(View.VISIBLE);
                        layoutEmpty.setVisibility(View.GONE);
                        updateCount();
                    }
                    break;
                case ERROR:
                    lottieLoading.setVisibility(View.GONE);
                    showEmpty();
                    Toast.makeText(getContext(), state.message, Toast.LENGTH_SHORT).show();
                    break;
            }
        });

        viewModel.loadFavorites();
    }

    private void showEmpty() {
        recyclerView.setVisibility(View.GONE);
        layoutEmpty.setVisibility(View.VISIBLE);
        textCount.setText("0 film");
    }

    private void updateCount() {
        int count = adapter.getMovieCount();
        textCount.setText(count + (count > 1 ? " films" : " film"));
    }
}
