package pl.autodrip;

import com.google.gson.Gson;
import net.fabricmc.loader.api.FabricLoader;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

/** Ustawienia zapisywane w config/autodrip.json */
public class Config {
    public boolean enabled = true;
    public boolean autoClose = true;
    public boolean hud = true;
    public int openDelay = 2;   // tickow od postawienia do otwarcia
    public int closeDelay = 6;  // tickow od otwarcia do zamkniecia
    public int color = 0;

    private static final Gson GSON = new Gson();

    private static Path path() {
        return FabricLoader.getInstance().getConfigDir().resolve("autodrip.json");
    }

    public static Config load() {
        try {
            Config config = GSON.fromJson(Files.readString(path()), Config.class);
            if (config != null) {
                config.openDelay = Math.max(2, Math.min(20, config.openDelay));
                config.closeDelay = Math.max(4, Math.min(40, config.closeDelay));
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
            System.err.println("[AutoDrip] Nie zapisano ustawien: " + e.getMessage());
        }
    }
}
