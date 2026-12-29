package pl.autodrip;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.widget.SliderWidget;
import net.minecraft.text.Text;

import java.util.Locale;
import java.util.function.IntConsumer;

/** Suwak opoznienia w tickach (1 tick = 0,05 s) */
public class TickSlider extends SliderWidget {
    private final String label;
    private final int min;
    private final int max;
    private final IntConsumer setter;

    public TickSlider(int x, int y, int width, String label, int min, int max, int current, IntConsumer setter) {
        super(x, y, width, 18, Text.empty(), (current - min) / (double) (max - min));
        this.label = label;
        this.min = min;
        this.max = max;
        this.setter = setter;
        updateMessage();
    }

    private int ticks() {
        return min + (int) Math.round(value * (max - min));
    }

    @Override
    protected void updateMessage() {
        // w konstruktorze SliderWidget pola moga byc jeszcze puste
        if (label != null) {
            setMessage(Text.literal(label + ": " + String.format(Locale.ROOT, "%.2f", ticks() / 20.0) + " s"));
        }
    }

    @Override
    protected void applyValue() {
        setter.accept(ticks());
    }

    @Override
    public void renderWidget(DrawContext context, int mouseX, int mouseY, float delta) {
        context.drawCenteredTextWithShadow(MinecraftClient.getInstance().textRenderer,
                getMessage(), getX() + width / 2, getY(), 0xFFFFFF);
        int end = getX() + 4 + (int) (value * (width - 8));
        Draw.round(context, getX(), getY() + 11, width, 6, 0xFF2A2A3A);
        context.fill(getX() + 1, getY() + 12, end, getY() + 16, AutoDrip.color());
        Draw.round(context, end - 4, getY() + 10, 8, 8, 0xFFFFFFFF);
    }
}
