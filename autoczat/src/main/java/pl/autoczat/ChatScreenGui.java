package pl.autoczat;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.TextFieldWidget;
import net.minecraft.text.Text;

import java.util.function.Consumer;

public class ChatScreenGui extends Screen {
    private static final int W = 260;
    private static final int H = 228;

    private final Config config = AutoCzat.CONFIG;
    private int left;
    private int top;

    public ChatScreenGui() {
        super(Text.literal("AutoCzat"));
    }

    @Override
    protected void init() {
        left = (width - W) / 2;
        top = (height - H) / 2;

        field(top + 44, config.first, value -> config.first = value);
        field(top + 82, config.second, value -> config.second = value);

        addDrawableChild(new DelaySlider(left + 12, top + 108, W - 24));

        addDrawableChild(new Toggle(left + 12, top + 134, "Losowo", () -> config.random,
                () -> config.random = !config.random));
        addDrawableChild(new Toggle(left + 134, top + 134, "Licznik", () -> config.hud,
                () -> config.hud = !config.hud));

        // Kolka motywow, ostatnie to tecza
        for (int i = 0; i <= AutoCzat.RAINBOW; i++) {
            final int index = i;
            addDrawableChild(new FancyButton(left + 58 + i * 27, top + 160, 14, 14, "Kolor " + (i + 1),
                    () -> config.color = index) {
                @Override
                public void renderWidget(DrawContext context, int mouseX, int mouseY, float delta) {
                    int grow = Math.round(hover(delta));
                    if (config.color == index) {
                        Draw.round(context, getX() - 2 - grow, getY() - 2 - grow, 18 + grow * 2, 18 + grow * 2, 0xFFFFFFFF);
                    }
                    int color = index == AutoCzat.RAINBOW ? Draw.rainbow(0f) : AutoCzat.COLORS[index];
                    Draw.round(context, getX() - grow, getY() - grow, 14 + grow * 2, 14 + grow * 2, color);
                }
            });
        }

        addDrawableChild(new FancyButton(left + 12, top + 184, W - 24, 24, startLabel(), () -> {
            config.save();
            AutoCzat.SPAMMER.toggle(client);
            if (AutoCzat.SPAMMER.running) {
                close();
            } else {
                clearAndInit();
            }
        }));
    }

    private void field(int y, String value, Consumer<String> onChange) {
        // Pole bez wlasnego tla: ramke rysujemy sami
        TextFieldWidget field = new TextFieldWidget(textRenderer, left + 19, y + 5, W - 38, 12, Text.literal("Wiadomosc"));
        field.setDrawsBackground(false);
        field.setMaxLength(256);
        field.setText(value);
        field.setChangedListener(onChange);
        addDrawableChild(field);
    }

    private String startLabel() {
        return AutoCzat.SPAMMER.running ? "ZATRZYMAJ" : "START";
    }

    @Override
    public void renderBackground(DrawContext context, int mouseX, int mouseY, float delta) {
        super.renderBackground(context, mouseX, mouseY, delta);
        int accent = AutoCzat.color();
        int glow = accent & 0x00FFFFFF;

        // Poswiata i ramka
        Draw.round(context, left - 6, top - 6, W + 12, H + 12, 0x18000000 | glow);
        Draw.round(context, left - 3, top - 3, W + 6, H + 6, 0x40000000 | glow);
        Draw.round(context, left - 1, top - 1, W + 2, H + 2, accent);
        Draw.round(context, left, top, W, H, 0xFF12121C);

        // Naglowek z gradientem
        context.fillGradient(left + 1, top + 2, left + W - 1, top + 26, 0x90000000 | glow, 0x00000000 | glow);

        // Pasek pod naglowkiem: odliczanie albo ozdobna linia
        boolean rainbow = config.color == AutoCzat.RAINBOW;
        int end = AutoCzat.SPAMMER.running ? (int) ((W - 24) * AutoCzat.SPAMMER.progress()) : W - 24;
        for (int x = 0; x < end; x++) {
            context.fill(left + 12 + x, top + 25, left + 13 + x, top + 27,
                    rainbow ? Draw.rainbow(x / (float) W) : accent);
        }

        // Tla pol tekstowych
        for (int y : new int[]{top + 44, top + 82}) {
            Draw.round(context, left + 12, y, W - 24, 18, 0xFF3A3A4A);
            Draw.round(context, left + 13, y + 1, W - 26, 16, 0xFF0B0B12);
        }
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        super.render(context, mouseX, mouseY, delta);
        context.drawCenteredTextWithShadow(textRenderer, "✦ AutoCzat ✦", width / 2, top + 10, 0xFFFFFF);
        context.drawTextWithShadow(textRenderer, "Wiadomosc 1", left + 13, top + 33, AutoCzat.color());
        context.drawTextWithShadow(textRenderer, "Wiadomosc 2", left + 13, top + 71, AutoCzat.color());
        context.drawTextWithShadow(textRenderer, "Motyw", left + 13, top + 163, 0xBBBBCC);
        String status = AutoCzat.SPAMMER.running ? "● dziala, wyslano " + AutoCzat.SPAMMER.sent : "○ zatrzymany";
        context.drawCenteredTextWithShadow(textRenderer, status, width / 2, top + 214,
                AutoCzat.SPAMMER.running ? 0x55FF55 : 0x888899);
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
