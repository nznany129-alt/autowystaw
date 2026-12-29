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
    public static Config CONFIG;
    public static final Spammer SPAMMER = new Spammer();
    private boolean openRequested;

    public static int color() {
        return COLORS[Math.floorMod(CONFIG.color, COLORS.length)];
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
            String text = "AutoCzat: " + SPAMMER.secondsLeft() + " s | wyslano " + SPAMMER.sent;
            int w = client.textRenderer.getWidth(text);
            context.fill(4, 4, w + 16, 20, 0xB0151520);
            context.fill(4, 4, 7, 20, color());
            context.drawTextWithShadow(client.textRenderer, text, 11, 8, 0xFFFFFF);
        });
    }
}
