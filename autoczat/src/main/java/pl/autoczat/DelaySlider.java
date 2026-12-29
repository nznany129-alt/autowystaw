package pl.autoczat;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.widget.SliderWidget;
import net.minecraft.text.Text;

/** Suwak odstepu miedzy wiadomosciami: 3-120 s */
public class DelaySlider extends SliderWidget {
    private static final int MIN = 3;
    private static final int MAX = 120;

    public DelaySlider(int x, int y, int width) {
        super(x, y, width, 18, Text.empty(),
                (Math.min(MAX, AutoCzat.CONFIG.seconds) - MIN) / (double) (MAX - MIN));
        updateMessage();
    }

    @Override
    protected void updateMessage() {
        setMessage(Text.literal("Co " + AutoCzat.CONFIG.seconds + " s"));
    }

    @Override
    protected void applyValue() {
        AutoCzat.CONFIG.seconds = MIN + (int) Math.round(value * (MAX - MIN));
    }

    @Override
    public void renderWidget(DrawContext context, int mouseX, int mouseY, float delta) {
        context.drawCenteredTextWithShadow(MinecraftClient.getInstance().textRenderer,
                getMessage(), getX() + width / 2, getY(), 0xFFFFFF);
        int end = getX() + 4 + (int) (value * (width - 8));
        Draw.round(context, getX(), getY() + 11, width, 6, 0xFF2A2A3A);
        context.fill(getX() + 1, getY() + 12, end, getY() + 16, AutoCzat.color());
        Draw.round(context, end - 4, getY() + 10, 8, 8, 0xFFFFFFFF);
    }
}
