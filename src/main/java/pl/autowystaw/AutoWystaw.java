package pl.autowystaw;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.command.v2.ClientCommandManager;
import net.fabricmc.fabric.api.client.command.v2.ClientCommandRegistrationCallback;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;
import org.lwjgl.glfw.GLFW;

public class AutoWystaw implements ClientModInitializer {
    public static final Seller SELLER = new Seller();
    private boolean openRequested;

    @Override
    public void onInitializeClient() {
        KeyBinding openKey = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "Otworz AutoWystaw", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_K, "AutoWystaw"));

        ClientCommandRegistrationCallback.EVENT.register((dispatcher, registry) ->
                dispatcher.register(ClientCommandManager.literal("autowystaw").executes(context -> {
                    openRequested = true;
                    return 1;
                })));

        ClientPlayConnectionEvents.DISCONNECT.register((handler, client) -> SELLER.reset());

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (openKey.wasPressed()) {
                openRequested = true;
            }
            if (openRequested && client.player != null) {
                openRequested = false;
                client.setScreen(new SellScreen());
            }
            SELLER.tick(client);
        });
    }
}
