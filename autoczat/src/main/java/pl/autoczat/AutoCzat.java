package pl.autoczat;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.command.v2.ClientCommandManager;
import net.fabricmc.fabric.api.client.command.v2.ClientCommandRegistrationCallback;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;
import org.lwjgl.glfw.GLFW;

public class AutoCzat implements ClientModInitializer {
    public static final int[] COLORS = {0xFF8B5CF6, 0xFF3B82F6, 0xFF22C55E, 0xFFEF4444, 0xFFF59E0B, 0xFFEC4899};
    /** Ostatni wybor koloru to animowana tecza */
    public static final int RAINBOW = COLORS.length;
    public static Config CONFIG;
    public static final Spammer SPAMMER = new Spammer();
    private boolean openRequested;

    public static int color() {
        int index = Math.floorMod(CONFIG.color, COLORS.length + 1);
        return index == RAINBOW ? Draw.rainbow(0f) : COLORS[index];
    }

    @Override
    public void onInitializeClient() {
        CONFIG = Config.load();

        KeyBinding openKey = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "Otworz AutoCzat", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_J, "AutoCzat"));
        KeyBinding toggleKey = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "Start / Stop", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_H, "AutoCzat"));

        ClientCommandRegistrationCallback.EVENT.register((dispatcher, registry) ->
                dispatcher.register(ClientCommandManager.literal("autoczat").executes(context -> {
                    openRequested = true;
                    return 1;
                })));

        ClientPlayConnectionEvents.DISCONNECT.register((handler, client) -> SPAMMER.reset());

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (openKey.wasPressed()) openRequested = true;
            while (toggleKey.wasPressed()) SPAMMER.toggle(client);
            if (openRequested && client.player != null) {
                openRequested = false;
                client.setScreen(new ChatScreenGui());
            }
            SPAMMER.tick(client);
        });

        HudRenderCallback.EVENT.register((context, tickCounter) -> {
            MinecraftClient client = MinecraftClient.getInstance();
            if (!SPAMMER.running || !CONFIG.hud || client.options.hudHidden) return;
            String text = "Nastepna za " + SPAMMER.secondsLeft() + " s";
            String count = "#" + SPAMMER.sent;
            int w = Math.max(130, client.textRenderer.getWidth(text + count) + 26);
            Draw.round(context, 5, 5, w, 30, 0xD012121C);
            context.drawTextWithShadow(client.textRenderer, "AutoCzat", 12, 10, color());
            context.drawTextWithShadow(client.textRenderer, count, 5 + w - 7 - client.textRenderer.getWidth(count), 10, 0xAAAAAA);
            context.drawTextWithShadow(client.textRenderer, text, 12, 20, 0xFFFFFF);
            context.fill(12, 31, 5 + w - 7, 33, 0xFF2A2A3A);
            context.fill(12, 31, 12 + (int) ((w - 14) * SPAMMER.progress()), 33, color());
        });
    }
}
