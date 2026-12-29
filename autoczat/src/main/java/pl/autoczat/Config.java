package pl.autoczat;

import com.google.gson.Gson;
import net.fabricmc.loader.api.FabricLoader;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

/** Ustawienia zapisywane w config/autoczat.json */
public class Config {
    public String first = "";
    public String second = "";
    public int seconds = 8;
    public int color = 0;
    public boolean random = false;
    public boolean hud = true;

    private static final Gson GSON = new Gson();

    private static Path path() {
        return FabricLoader.getInstance().getConfigDir().resolve("autoczat.json");
    }

    public static Config load() {
        try {
            Config config = GSON.fromJson(Files.readString(path()), Config.class);
            if (config != null) {
                if (config.first == null) config.first = "";
                if (config.second == null) config.second = "";
                config.seconds = Math.max(3, Math.min(600, config.seconds));
                return config;
            }
        } catch (IOException | RuntimeException ignored) {
            // brak pliku lub uszkodzony: ustawienia domyslne
        }
        return new Config();
    }

    public void save() {
        try {
            Files.writeString(path(), GSON.toJson(this));
        } catch (IOException e) {
            System.err.println("[AutoCzat] Nie zapisano ustawien: " + e.getMessage());
        }
    }
}
