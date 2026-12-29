package pl.autoczat;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.TextFieldWidget;
import net.minecraft.text.Text;

public class ChatScreenGui extends Screen {
    private final Config config = AutoCzat.CONFIG;
    private int left;
    private int top;

    public ChatScreenGui() {
        super(Text.literal("AutoCzat"));
    }

    private int accent() {
        return AutoCzat.color();
    }

    @Override
    protected void init() {
        left = width / 2 - 130;
        top = height / 2 - 105;

        field(top + 38, config.first, value -> config.first = value);
        field(top + 74, config.second, value -> config.second = value);

        addDrawableChild(new FlatButton(left + 10, top + 100, 30, 18, "-", this::accent,
                b -> config.seconds = Math.max(3, config.seconds - 1)));
        addDrawableChild(new FlatButton(left + 220, top + 100, 30, 18, "+", this::accent,
                b -> config.seconds = Math.min(600, config.seconds + 1)));

        addDrawableChild(new FlatButton(left + 10, top + 123, 118, 18, orderLabel(), this::accent, b -> {
            config.random = !config.random;
            b.setMessage(Text.literal(orderLabel()));
        }));
        addDrawableChild(new FlatButton(left + 132, top + 123, 118, 18, hudLabel(), this::accent, b -> {
            config.hud = !config.hud;
            b.setMessage(Text.literal(hudLabel()));
        }));

        // Kolorowe kwadraty do wyboru motywu
        for (int i = 0; i < AutoCzat.COLORS.length; i++) {
            final int index = i;
            addDrawableChild(new FlatButton(left + 62 + i * 32, top + 148, 26, 14, "",
                    () -> AutoCzat.COLORS[index], b -> config.color = index) {
                @Override
                public void renderWidget(DrawContext context, int mouseX, int mouseY, float delta) {
                    if (config.color == index) {
                        context.fill(getX() - 2, getY() - 2, getX() + width + 2, getY() + height + 2, 0xFFFFFFFF);
                    }
                    context.fill(getX(), getY(), getX() + width, getY() + height, AutoCzat.COLORS[index]);
                }
            });
        }

        addDrawableChild(new FlatButton(left + 10, top + 172, 240, 24, startLabel(), this::accent, b -> {
            config.save();
            AutoCzat.SPAMMER.toggle(client);
            if (AutoCzat.SPAMMER.running) {
                close();
            } else {
                b.setMessage(Text.literal(startLabel()));
            }
        }));
    }

    private void field(int y, String value, java.util.function.Consumer<String> onChange) {
        TextFieldWidget field = new TextFieldWidget(textRenderer, left + 10, y, 240, 18, Text.literal("Wiadomosc"));
        field.setMaxLength(256);
        field.setText(value);
        field.setChangedListener(onChange);
        addDrawableChild(field);
    }

    private String orderLabel() {
        return config.random ? "Kolejnosc: losowa" : "Kolejnosc: na zmiane";
    }

    private String hudLabel() {
        return config.hud ? "Licznik: wlaczony" : "Licznik: ukryty";
    }

    private String startLabel() {
        return AutoCzat.SPAMMER.running ? "STOP" : "START";
    }

    @Override
    public void renderBackground(DrawContext context, int mouseX, int mouseY, float delta) {
        super.renderBackground(context, mouseX, mouseY, delta);
        context.fill(left - 2, top - 2, left + 262, top + 204, accent());
        context.fill(left, top, left + 260, top + 202, 0xF0151520);
        context.fill(left, top, left + 260, top + 20, accent());
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        super.render(context, mouseX, mouseY, delta);
        context.drawCenteredTextWithShadow(textRenderer, "AutoCzat", width / 2, top + 6, 0xFFFFFF);
        context.drawTextWithShadow(textRenderer, "Wiadomosc 1", left + 10, top + 27, accent());
        context.drawTextWithShadow(textRenderer, "Wiadomosc 2", left + 10, top + 63, accent());
        context.drawCenteredTextWithShadow(textRenderer, "Co " + config.seconds + " s", width / 2, top + 105, 0xFFFFFF);
        context.drawTextWithShadow(textRenderer, "Kolor:", left + 10, top + 151, 0xFFFFFF);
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
