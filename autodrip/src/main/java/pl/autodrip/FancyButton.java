package pl.autodrip;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.narration.NarrationMessageBuilder;
import net.minecraft.client.gui.widget.PressableWidget;
import net.minecraft.text.Text;

/** Zaokraglony przycisk z plynnym podswietleniem */
public class FancyButton extends PressableWidget {
    private final Runnable action;
    private float hover;

    public FancyButton(int x, int y, int width, int height, String label, Runnable action) {
        super(x, y, width, height, Text.literal(label));
        this.action = action;
    }

    @Override
    public void onPress() {
        action.run();
    }

    /** Plynne przejscie 0..1 po najechaniu myszka */
    protected float hover(float delta) {
        hover += ((isHovered() ? 1f : 0f) - hover) * Math.min(1f, delta * 0.5f);
        return hover;
    }

    @Override
    public void renderWidget(DrawContext context, int mouseX, int mouseY, float delta) {
        float h = hover(delta);
        int lift = Math.round(h);
        Draw.round(context, getX(), getY() - lift, width, height, AutoDrip.color());
        Draw.round(context, getX() + 1, getY() + 1 - lift, width - 2, height - 2,
                h > 0.5f ? 0xC0151520 : 0xE8151520);
        context.drawCenteredTextWithShadow(MinecraftClient.getInstance().textRenderer,
                getMessage(), getX() + width / 2, getY() + (height - 8) / 2 - lift, 0xFFFFFF);
    }

    @Override
    protected void appendClickableNarrations(NarrationMessageBuilder builder) {
        appendDefaultNarrations(builder);
    }
}
