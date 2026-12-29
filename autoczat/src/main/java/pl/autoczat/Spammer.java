package pl.autoczat;

import net.minecraft.client.MinecraftClient;
import net.minecraft.text.Text;

import java.util.concurrent.ThreadLocalRandom;

public class Spammer {
    public boolean running;
    public int sent;
    private int ticksLeft;
    private boolean secondNext;

    public void toggle(MinecraftClient client) {
        if (running) {
            running = false;
            message(client, "Wylaczony. Wyslano: " + sent);
            return;
        }
        Config config = AutoCzat.CONFIG;
        if (config.first.isBlank() && config.second.isBlank()) {
            message(client, "Najpierw wpisz wiadomosc.");
            return;
        }
        running = true;
        sent = 0;
        secondNext = false;
        ticksLeft = 20;
        message(client, "Wlaczony, co " + config.seconds + " s.");
    }

    public void reset() {
        running = false;
    }

    public int secondsLeft() {
        return (ticksLeft + 19) / 20;
    }

    /** 0..1: ile zostalo do nastepnej wiadomosci (do paska) */
    public float progress() {
        float total = AutoCzat.CONFIG.seconds * 20f;
        return Math.max(0f, Math.min(1f, 1f - ticksLeft / total));
    }

    public void tick(MinecraftClient client) {
        if (!running || client.player == null) return;
        // Pauza, gdy edytujesz ustawienia
        if (client.currentScreen instanceof ChatScreenGui) return;
        if (--ticksLeft > 0) return;

        Config config = AutoCzat.CONFIG;
        boolean useSecond = config.random ? ThreadLocalRandom.current().nextBoolean() : secondNext;
        secondNext = !secondNext;

        String text = useSecond ? config.second : config.first;
        if (text.isBlank()) text = useSecond ? config.first : config.second;
        text = text.strip();

        if (text.startsWith("/")) {
            client.player.networkHandler.sendChatCommand(text.substring(1));
        } else if (!text.isEmpty()) {
            client.player.networkHandler.sendChatMessage(text);
        }
        sent++;
        ticksLeft = config.seconds * 20;
    }

    private void message(MinecraftClient client, String text) {
        if (client.player != null) {
            client.player.sendMessage(Text.literal("[AutoCzat] " + text), false);
        }
    }
}
