package pl.autodrip;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.block.TrapdoorBlock;
import net.minecraft.block.enums.BlockHalf;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;
import net.minecraft.item.Items;
import net.minecraft.text.Text;
import net.minecraft.util.Hand;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.Direction;
import org.lwjgl.glfw.GLFW;

public class AutoDrip implements ClientModInitializer {
    // -1 = nic sie nie dzieje
    private int step = -1;
    private BlockHitResult target;
    private boolean wasSneaking;

    @Override
    public void onInitializeClient() {
        KeyBinding key = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "Drip pod klapa", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_V, "AutoDrip"));

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            boolean pressed = false;
            while (key.wasPressed()) pressed = true;

            if (client.player == null || client.world == null || client.interactionManager == null) {
                step = -1;
                return;
            }
            if (step >= 0) {
                run(client);
            } else if (pressed && client.currentScreen == null) {
                begin(client);
            }
        });
    }

    private void begin(MinecraftClient client) {
        if (!client.player.getMainHandStack().isOf(Items.POINTED_DRIPSTONE)) {
            info(client, "Wez dripstone do reki.");
            return;
        }
        if (!(client.crosshairTarget instanceof BlockHitResult hit)
                || hit.getType() != HitResult.Type.BLOCK
                || hit.getSide() != Direction.DOWN
                || !isReady(client.world.getBlockState(hit.getBlockPos()))
                || !client.world.getBlockState(hit.getBlockPos().down()).isAir()) {
            info(client, "Spojrz od dolu na zamknieta klape (dolna polowa bloku).");
            return;
        }
        target = hit;
        wasSneaking = client.options.sneakKey.isPressed();
        sneak(client, true);
        step = 0;
    }

    private void run(MinecraftClient client) {
        step++;
        if (step == 2) {
            // Na kucaka dripstone stawia sie zamiast otwierac klape
            if (client.player.getMainHandStack().isOf(Items.POINTED_DRIPSTONE)) {
                click(client);
            }
        } else if (step == 3) {
            sneak(client, false);
        } else if (step == 5) {
            boolean placed = client.world.getBlockState(target.getBlockPos().down()).isOf(Blocks.POINTED_DRIPSTONE);
            if (placed && isReady(client.world.getBlockState(target.getBlockPos()))) {
                click(client);
            }
            sneak(client, wasSneaking);
            step = -1;
        }
    }

    /** Zamknieta klapa w dolnej polowie bloku, ktora da sie otworzyc reka */
    private boolean isReady(BlockState state) {
        return state.getBlock() instanceof TrapdoorBlock
                && !state.isOf(Blocks.IRON_TRAPDOOR)
                && !state.get(TrapdoorBlock.OPEN)
                && state.get(TrapdoorBlock.HALF) == BlockHalf.BOTTOM;
    }

    private void click(MinecraftClient client) {
        client.interactionManager.interactBlock(client.player, Hand.MAIN_HAND, target);
        client.player.swingHand(Hand.MAIN_HAND);
    }

    private void sneak(MinecraftClient client, boolean want) {
        KeyBinding key = client.options.sneakKey;
        if (client.options.getSneakToggled().getValue()) {
            // Tryb przelaczania: kazde "wcisniecie" zmienia stan
            if (key.isPressed() != want) key.setPressed(true);
        } else {
            key.setPressed(want);
        }
    }

    private void info(MinecraftClient client, String text) {
        client.player.sendMessage(Text.literal("[AutoDrip] " + text), true);
    }
}
