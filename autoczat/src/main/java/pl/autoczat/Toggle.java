package pl.autoczat;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;

import java.util.function.BooleanSupplier;

/** Przelacznik wlacz/wylacz */
public class Toggle extends FancyButton {
    private final BooleanSupplier state;
    private final String label;
    private float knob;

    public Toggle(int x, int y, String label, BooleanSupplier state, Runnable action) {
        super(x, y, 116, 16, label, action);
        this.label = label;
        this.state = state;
        this.knob = state.getAsBoolean() ? 1f : 0f;
    }

    @Override
    public void renderWidget(DrawContext context, int mouseX, int mouseY, float delta) {
        knob += ((state.getAsBoolean() ? 1f : 0f) - knob) * Math.min(1f, delta * 0.6f);
        Draw.round(context, getX(), getY() + 2, 26, 12, state.getAsBoolean() ? AutoCzat.color() : 0xFF3A3A4A);
        Draw.round(context, getX() + 2 + Math.round(knob * 14), getY() + 4, 8, 8, 0xFFFFFFFF);
        context.drawTextWithShadow(MinecraftClient.getInstance().textRenderer, label,
                getX() + 32, getY() + 4, isHovered() ? 0xFFFFFF : 0xBBBBCC);
    }
}
