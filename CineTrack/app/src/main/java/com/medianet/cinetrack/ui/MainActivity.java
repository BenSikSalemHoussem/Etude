package com.medianet.cinetrack.ui;

import android.content.Intent;
import android.os.Bundle;
import android.widget.TextView;

import androidx.appcompat.app.AppCompatActivity;
import androidx.appcompat.widget.Toolbar;
import androidx.drawerlayout.widget.DrawerLayout;
import androidx.navigation.NavController;
import androidx.navigation.fragment.NavHostFragment;
import androidx.navigation.ui.AppBarConfiguration;
import androidx.navigation.ui.NavigationUI;

import com.google.android.material.bottomnavigation.BottomNavigationView;
import com.google.android.material.navigation.NavigationView;
import com.google.firebase.auth.FirebaseAuth;
import com.google.firebase.auth.FirebaseUser;
import com.medianet.cinetrack.R;
import com.medianet.cinetrack.ui.auth.LoginActivity;

public class MainActivity extends AppCompatActivity {

    private DrawerLayout drawerLayout;
    private NavController navController;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        Toolbar toolbar = findViewById(R.id.toolbar);
        setSupportActionBar(toolbar);

        drawerLayout = findViewById(R.id.drawerLayout);
        BottomNavigationView bottomNav = findViewById(R.id.bottomNav);
        NavigationView navigationView = findViewById(R.id.navigationView);

        // NavController depuis le NavHostFragment
        NavHostFragment navHostFragment = (NavHostFragment) getSupportFragmentManager()
                .findFragmentById(R.id.navHostFragment);
        navController = navHostFragment.getNavController();

        // Fragments "top level" — pas de flèche retour sur ces écrans
        AppBarConfiguration appBarConfig = new AppBarConfiguration.Builder(
                R.id.homeFragment,
                R.id.geminiChatFragment,
                R.id.watchlistFragment,
                R.id.profileFragment,
                R.id.aboutFragment
        ).setOpenableLayout(drawerLayout).build();

        // Connecter Toolbar + Drawer
        NavigationUI.setupActionBarWithNavController(this, navController, appBarConfig);

        // Connecter BottomNav
        NavigationUI.setupWithNavController(bottomNav, navController);

        // Connecter Drawer
        NavigationUI.setupWithNavController(navigationView, navController);

        // Gérer la déconnexion depuis le Drawer
        navigationView.setNavigationItemSelectedListener(item -> {
            int id = item.getItemId();
            if (id == R.id.action_logout) {
                logout();
                return true;
            }
            // laisser NavigationUI gérer les autres items
            boolean handled = NavigationUI.onNavDestinationSelected(item, navController);
            drawerLayout.closeDrawers();
            return handled;
        });

        // Remplir le header du Drawer avec les infos Firebase
        updateDrawerHeader(navigationView);
    }

    private void updateDrawerHeader(NavigationView navigationView) {
        FirebaseUser user = FirebaseAuth.getInstance().getCurrentUser();
        if (user != null) {
            TextView textName  = navigationView.getHeaderView(0).findViewById(R.id.textUserName);
            TextView textEmail = navigationView.getHeaderView(0).findViewById(R.id.textUserEmail);
            textName.setText(user.getDisplayName() != null ? user.getDisplayName() : "Utilisateur");
            textEmail.setText(user.getEmail());
        }
    }

    private void logout() {
        FirebaseAuth.getInstance().signOut();
        startActivity(new Intent(this, LoginActivity.class));
        finishAffinity();
    }

    @Override
    public boolean onSupportNavigateUp() {
        return NavigationUI.navigateUp(navController, drawerLayout)
                || super.onSupportNavigateUp();
    }
}