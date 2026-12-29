package pl.kowal;

import com.google.gson.Gson;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.network.PlayerListEntry;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;
import net.minecraft.entity.EquipmentSlot;
import net.minecraft.item.ItemStack;
import net.minecraft.util.math.MathHelper;
import org.lwjgl.glfw.GLFW;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayDeque;

public class KowalHud implements ClientModInitializer {
    public static final String[] NAMES = {"FPS", "CPS", "Ping", "Pozycja", "Klawisze", "Zbroja", "Zegar", "Sesja"};
    public static final int[] COLORS = {0xFF7C3AED, 0xFFB91C1C, 0xFFEA580C, 0xFF15803D, 0xFF0369A1};

    public static class Config {
        public int[] x = {5, 5, 5, 5, 5, 140, 90, 90};
        public int[] y = {5, 23, 41, 59, 80, 5, 5, 23};
        public boolean[] on = {true, true, true, true, true, true, true, false};
        public int color = 0; // 5 = tecza
    }

    public static Config config = new Config();
    private static final long START = System.currentTimeMillis();
    private static final ArrayDeque<Long> LEFT = new ArrayDeque<>();
    private static final ArrayDeque<Long> RIGHT = new ArrayDeque<>();
    private static boolean leftDown;
    private static boolean rightDown;

    private static Path path() {
        return FabricLoader.getInstance().getConfigDir().resolve("kowalhud.json");
    }

    public static void save() {
        try {
            Files.writeString(path(), new Gson().toJson(config));
        } catch (IOException e) {
            System.err.println("[Kowal HUD] " + e.getMessage());
        }
    }

    private static void load() {
        try {
            Config loaded = new Gson().fromJson(Files.readString(path()), Config.class);
            if (loaded != null && loaded.x.length == NAMES.length && loaded.y.length == NAMES.length
                    && loaded.on.length == NAMES.length) {
                config = loaded;
            }
        } catch (IOException | RuntimeException ignored) {
            // brak pliku: ustawienia domyslne
        }
    }

    public static int color() {
        if (config.color >= 0 && config.color < COLORS.length) return COLORS[config.color];
        return 0xFF000000 | MathHelper.hsvToRgb((System.currentTimeMillis() % 4000L) / 4000f, 0.7f, 1f);
    }

    @Override
    public void onInitializeClient() {
        load();
        KeyBinding menu = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "Edytor HUD", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_RIGHT_SHIFT, "Kowal Client"));
        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (menu.wasPressed()) {
                if (client.player != null) client.setScreen(new HudEditor());
            }
        });
        HudRenderCallback.EVENT.register((context, tickCounter) -> {
            MinecraftClient client = MinecraftClient.getInstance();
            countClicks(client);
            if (client.player == null || client.options.hudHidden || client.currentScreen instanceof HudEditor
                    || client.getDebugHud().shouldShowDebugHud()) return;
            for (int i = 0; i < NAMES.length; i++) {
                if (config.on[i]) draw(context, client, i, config.x[i], config.y[i]);
            }
        });
    }

    // Czytamy stan myszy, zeby nie zabierac klikniec grze
    private static void countClicks(MinecraftClient client) {
        long window = client.getWindow().getHandle();
        boolean active = client.currentScreen == null;
        boolean l = active && GLFW.glfwGetMouseButton(window, GLFW.GLFW_MOUSE_BUTTON_LEFT) == GLFW.GLFW_PRESS;
        boolean r = active && GLFW.glfwGetMouseButton(window, GLFW.GLFW_MOUSE_BUTTON_RIGHT) == GLFW.GLFW_PRESS;
        long now = System.currentTimeMillis();
        if (l && !leftDown) LEFT.add(now);
        if (r && !rightDown) RIGHT.add(now);
        leftDown = l;
        rightDown = r;
        while (!LEFT.isEmpty() && now - LEFT.peek() > 1000) LEFT.poll();
        while (!RIGHT.isEmpty() && now - RIGHT.peek() > 1000) RIGHT.poll();
    }

    public static int width(int i) {
        return i == 4 ? 62 : i == 5 ? 76 : i == 3 ? 130 : 78;
    }

    public static int height(int i) {
        return i == 4 ? 62 : i == 5 ? 20 : 16;
    }

    public static void draw(DrawContext context, MinecraftClient client, int i, int x, int y) {
        if (i == 4) {
            key(context, client, x + 21, y, 20, "W", client.options.forwardKey.isPressed());
            key(context, client, x, y + 21, 20, "A", client.options.leftKey.isPressed());
            key(context, client, x + 21, y + 21, 20, "S", client.options.backKey.isPressed());
            key(context, client, x + 42, y + 21, 20, "D", client.options.rightKey.isPressed());
            key(context, client, x, y + 42, 62, "SPACJA", client.options.jumpKey.isPressed());
            return;
        }
        context.fill(x, y, x + width(i), y + height(i), 0xA00B0B10);
        context.fill(x, y, x + 2, y + height(i), color());
        if (i == 5) {
            EquipmentSlot[] slots = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};
            for (int s = 0; s < slots.length; s++) {
                ItemStack stack = client.player.getEquippedStack(slots[s]);
                context.drawItem(stack, x + 4 + s * 18, y + 2);
                context.drawStackOverlay(client.textRenderer, stack, x + 4 + s * 18, y + 2);
            }
            return;
        }
        context.drawTextWithShadow(client.textRenderer, text(client, i), x + 7, y + 4, 0xFFFFFF);
    }

    private static String text(MinecraftClient client, int i) {
        switch (i) {
            case 0:
                return client.getCurrentFps() + " FPS";
            case 1:
                return LEFT.size() + " | " + RIGHT.size() + " CPS";
            case 2:
                PlayerListEntry entry = client.getNetworkHandler() == null ? null
                        : client.getNetworkHandler().getPlayerListEntry(client.player.getUuid());
                return (entry == null ? 0 : entry.getLatency()) + " ms";
            case 3:
                return client.player.getBlockX() + " " + client.player.getBlockY() + " " + client.player.getBlockZ()
                        + " " + client.player.getHorizontalFacing().getName();
            case 6:
                return LocalTime.now().format(DateTimeFormatter.ofPattern("HH:mm"));
            default:
                long s = (System.currentTimeMillis() - START) / 1000;
                return String.format("%d:%02d:%02d", s / 3600, s / 60 % 60, s % 60);
        }
    }

    private static void key(DrawContext context, MinecraftClient client, int x, int y, int w, String label, boolean down) {
        context.fill(x, y, x + w, y + 20, down ? color() : 0xA00B0B10);
        context.drawCenteredTextWithShadow(client.textRenderer, label, x + w / 2, y + 6, 0xFFFFFF);
    }
}
