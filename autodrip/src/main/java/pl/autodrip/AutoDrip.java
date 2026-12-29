package pl.autodrip;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.command.v2.ClientCommandManager;
import net.fabricmc.fabric.api.client.command.v2.ClientCommandRegistrationCallback;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.block.TrapdoorBlock;
import net.minecraft.block.enums.BlockHalf;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;
import net.minecraft.item.Items;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.Vec3d;
import org.lwjgl.glfw.GLFW;

/** Po postawieniu dripstone pod klapa sam ja otwiera. */
public class AutoDrip implements ClientModInitializer {
    public static final int[] COLORS = {0xFF8B5CF6, 0xFF3B82F6, 0xFF22C55E, 0xFFEF4444, 0xFFF59E0B, 0xFFEC4899};
    public static final int RAINBOW = COLORS.length;
    public static Config CONFIG;
    public static int drops;
    private boolean openRequested;
    // Klapa, pod ktora gracz wlasnie stawia dripstone (null = nic)
    private BlockPos trapdoor;
    private int ticks;
    private boolean releasing;
    // true = mod sam kuca, zeby postawic dripstone zamiast otworzyc klape
    private boolean placing;
    private boolean ownClick;
    // true = klapa otwarta, czekamy z zamknieciem az dripstone odpadnie
    private boolean closing;

    public static int color() {
        int index = Math.floorMod(CONFIG.color, COLORS.length + 1);
        return index == RAINBOW ? Draw.rainbow(0f) : COLORS[index];
    }

    @Override
    public void onInitializeClient() {
        CONFIG = Config.load();
        KeyBinding menuKey = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "Otworz menu", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_B, "AutoDrip"));
        ClientCommandRegistrationCallback.EVENT.register((dispatcher, registry) ->
                dispatcher.register(ClientCommandManager.literal("autodrip").executes(context -> {
                    openRequested = true;
                    return 1;
                })));

        HudRenderCallback.EVENT.register((context, tickCounter) -> {
            MinecraftClient client = MinecraftClient.getInstance();
            if (!CONFIG.hud || client.options.hudHidden) return;
            String text = CONFIG.enabled ? "AutoDrip ON | " + drops : "AutoDrip OFF";
            int w = client.textRenderer.getWidth(text) + 14;
            int y = 40; // pod licznikiem AutoCzata
            Draw.round(context, 5, y, w, 16, 0xD012121C);
            context.fill(5, y + 3, 7, y + 13, CONFIG.enabled ? color() : 0xFF666677);
            context.drawTextWithShadow(client.textRenderer, text, 12, y + 4, 0xFFFFFF);
        });

        KeyBinding key = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "Wlacz / wylacz", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_V, "AutoDrip"));

        UseBlockCallback.EVENT.register((player, world, hand, hit) -> {
            if (!world.isClient || !CONFIG.enabled || ownClick
                    || !player.getStackInHand(hand).isOf(Items.POINTED_DRIPSTONE)) {
                return ActionResult.PASS;
            }
            // Trwa sekwencja: kolejne klikniecia nie moga otworzyc klapy za wczesnie
            if (trapdoor != null) return ActionResult.FAIL;

            BlockPos clicked = hit.getBlockPos();
            // Zwykly prawy klik od spodu klapy: blokujemy otwarcie i stawiamy sami na kucaka
            if (!player.isSneaking() && hit.getSide() == Direction.DOWN
                    && isReady(world.getBlockState(clicked))
                    && world.getBlockState(clicked.down()).isAir()) {
                trapdoor = clicked;
                placing = true;
                ticks = 0;
                return ActionResult.FAIL;
            }
            // Gracz sam stawia pod klapa (Shift albo klik w sasiedni blok)
            BlockPos above = clicked.offset(hit.getSide()).up();
            if (isReady(world.getBlockState(above)) && world.getBlockState(above.down()).isAir()) {
                trapdoor = above;
                ticks = 0;
            }
            return ActionResult.PASS;
        });

        // Przytrzymany Shift nie moze wrocic w trakcie otwierania
        ClientTickEvents.START_CLIENT_TICK.register(client -> {
            if (placing) sneak(client, true);
            if (releasing) sneak(client, false);
        });

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (key.wasPressed()) {
                CONFIG.enabled = !CONFIG.enabled;
                CONFIG.save();
                if (client.player != null) {
                    client.player.sendMessage(Text.literal(
                            "[AutoDrip] " + (CONFIG.enabled ? "wlaczony" : "wylaczony")), true);
                }
            }
            while (menuKey.wasPressed()) openRequested = true;
            if (openRequested && client.player != null) {
                openRequested = false;
                client.setScreen(new DripScreen());
            }
            if (trapdoor != null) run(client);
        });
    }

    private void run(MinecraftClient client) {
        if (client.player == null || client.world == null || client.interactionManager == null) {
            trapdoor = null;
            releasing = false;
            placing = false;
            closing = false;
            return;
        }
        ticks++;
        if (placing) {
            sneak(client, true);
            if (ticks >= 2) {
                if (client.player.getMainHandStack().isOf(Items.POINTED_DRIPSTONE)) {
                    click(client);
                }
                placing = false;
                ticks = 0;
            }
        } else if (!releasing) {
            if (client.world.getBlockState(trapdoor.down()).isOf(Blocks.POINTED_DRIPSTONE)) {
                releasing = true;
                ticks = 0;
                sneak(client, false);
            } else if (ticks > 5) {
                trapdoor = null; // dripstone sie nie postawil
                restoreSneak(client);
            }
        } else if (closing) {
            boolean fallen = !client.world.getBlockState(trapdoor.down()).isOf(Blocks.POINTED_DRIPSTONE);
            // Czekamy, az serwer zrzuci dripstone; w razie laga i tak zamykamy
            if (ticks >= CONFIG.closeDelay + 14 || (fallen && ticks >= CONFIG.closeDelay)) {
                BlockState state = client.world.getBlockState(trapdoor);
                if (state.getBlock() instanceof TrapdoorBlock && state.get(TrapdoorBlock.OPEN)) {
                    click(client);
                }
                closing = false;
                releasing = false;
                trapdoor = null;
                restoreSneak(client);
            }
        } else if (ticks >= CONFIG.openDelay) {
            if (isReady(client.world.getBlockState(trapdoor))) {
                click(client);
                drops++;
            }
            if (CONFIG.autoClose) {
                closing = true;
                ticks = 0;
            } else {
                releasing = false;
                trapdoor = null;
                restoreSneak(client);
            }
        }
    }

    /** Klikniecie w spod klapy */
    private void click(MinecraftClient client) {
        ownClick = true;
        client.interactionManager.interactBlock(client.player, Hand.MAIN_HAND,
                new BlockHitResult(Vec3d.ofBottomCenter(trapdoor), Direction.DOWN, trapdoor, false));
        ownClick = false;
        client.player.swingHand(Hand.MAIN_HAND);
    }

    /** Wracamy do tego, co gracz faktycznie trzyma */
    private void restoreSneak(MinecraftClient client) {
        if (!client.options.getSneakToggled().getValue()) {
            sneak(client, isHeld(client, client.options.sneakKey));
        }
    }

    /** Zamknieta klapa w dolnej polowie bloku, ktora da sie otworzyc reka */
    private boolean isReady(BlockState state) {
        return state.getBlock() instanceof TrapdoorBlock
                && !state.isOf(Blocks.IRON_TRAPDOOR)
                && !state.get(TrapdoorBlock.OPEN)
                && state.get(TrapdoorBlock.HALF) == BlockHalf.BOTTOM;
    }

    private boolean isHeld(MinecraftClient client, KeyBinding binding) {
        InputUtil.Key bound = KeyBindingHelper.getBoundKeyOf(binding);
        return bound.getCategory() == InputUtil.Type.KEYSYM
                && InputUtil.isKeyPressed(client.getWindow().getHandle(), bound.getCode());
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
}
