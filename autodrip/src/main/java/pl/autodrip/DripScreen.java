package pl.autodrip;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.text.Text;

public class DripScreen extends Screen {
    private static final int W = 260;
    private static final int H = 206;

    private final Config config = AutoDrip.CONFIG;
    private int left;
    private int top;

    public DripScreen() {
        super(Text.literal("AutoDrip"));
    }

    @Override
    protected void init() {
        left = (width - W) / 2;
        top = (height - H) / 2;

        addDrawableChild(new Toggle(left + 12, top + 34, "Mod", () -> config.enabled,
                () -> config.enabled = !config.enabled));
        addDrawableChild(new Toggle(left + 134, top + 34, "Zamykanie", () -> config.autoClose,
                () -> config.autoClose = !config.autoClose));
        addDrawableChild(new Toggle(left + 12, top + 54, "Licznik", () -> config.hud,
                () -> config.hud = !config.hud));

        addDrawableChild(new TickSlider(left + 12, top + 76, W - 24, "Otwarcie po", 2, 20,
                config.openDelay, v -> config.openDelay = v));
        addDrawableChild(new TickSlider(left + 12, top + 100, W - 24, "Zamkniecie po", 4, 40,
                config.closeDelay, v -> config.closeDelay = v));

        preset(left + 12, "Turbo", 2, 4);
        preset(left + 93, "Normalny", 2, 6);
        preset(left + 174, "Duzy ping", 5, 12);

        // Kolka motywow, ostatnie to tecza
        for (int i = 0; i <= AutoDrip.RAINBOW; i++) {
            final int index = i;
            addDrawableChild(new FancyButton(left + 58 + i * 27, top + 154, 14, 14, "Kolor " + (i + 1),
                    () -> config.color = index) {
                @Override
                public void renderWidget(DrawContext context, int mouseX, int mouseY, float delta) {
                    int grow = Math.round(hover(delta));
                    if (config.color == index) {
                        Draw.round(context, getX() - 2 - grow, getY() - 2 - grow, 18 + grow * 2, 18 + grow * 2, 0xFFFFFFFF);
                    }
                    int color = index == AutoDrip.RAINBOW ? Draw.rainbow(0f) : AutoDrip.COLORS[index];
                    Draw.round(context, getX() - grow, getY() - grow, 14 + grow * 2, 14 + grow * 2, color);
                }
            });
        }

        addDrawableChild(new FancyButton(left + 12, top + 178, W - 24, 20, "Gotowe", this::close));
    }

    private void preset(int x, String name, int open, int shut) {
        addDrawableChild(new FancyButton(x, top + 126, 74, 18, name, () -> {
            config.openDelay = open;
            config.closeDelay = shut;
            clearAndInit();
        }));
    }

    @Override
    public void renderBackground(DrawContext context, int mouseX, int mouseY, float delta) {
        super.renderBackground(context, mouseX, mouseY, delta);
        int accent = AutoDrip.color();
        int glow = accent & 0x00FFFFFF;

        Draw.round(context, left - 6, top - 6, W + 12, H + 12, 0x18000000 | glow);
        Draw.round(context, left - 3, top - 3, W + 6, H + 6, 0x40000000 | glow);
        Draw.round(context, left - 1, top - 1, W + 2, H + 2, accent);
        Draw.round(context, left, top, W, H, 0xFF12121C);
        context.fillGradient(left + 1, top + 2, left + W - 1, top + 26, 0x90000000 | glow, 0x00000000 | glow);

        boolean rainbow = config.color == AutoDrip.RAINBOW;
        for (int x = 0; x < W - 24; x++) {
            context.fill(left + 12 + x, top + 25, left + 13 + x, top + 27,
                    rainbow ? Draw.rainbow(x / (float) W) : accent);
        }
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        super.render(context, mouseX, mouseY, delta);
        context.drawCenteredTextWithShadow(textRenderer, "✦ AutoDrip ✦", width / 2, top + 10, 0xFFFFFF);
        context.drawTextWithShadow(textRenderer, "Drip: " + AutoDrip.drops, left + 140, top + 58, 0xBBBBCC);
        context.drawTextWithShadow(textRenderer, "Motyw", left + 13, top + 157, 0xBBBBCC);
    }

    @Override
    public void removed() {
        config.save();
    }

    @Override
    public boolean shouldPause() {
        return false;
    }
}
