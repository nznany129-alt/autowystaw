package pl.autoczat;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.narration.NarrationMessageBuilder;
import net.minecraft.client.gui.widget.PressableWidget;
import net.minecraft.text.Text;

import java.util.function.Consumer;
import java.util.function.IntSupplier;

/** Plaski przycisk w wybranym kolorze */
public class FlatButton extends PressableWidget {
    private final IntSupplier color;
    private final Consumer<FlatButton> action;

    public FlatButton(int x, int y, int width, int height, String label, IntSupplier color, Consumer<FlatButton> action) {
        super(x, y, width, height, Text.literal(label));
        this.color = color;
        this.action = action;
    }

    @Override
    public void onPress() {
        action.accept(this);
    }

    @Override
    public void renderWidget(DrawContext context, int mouseX, int mouseY, float delta) {
        int x = getX(), y = getY();
        context.fill(x, y, x + width, y + height, isHovered() ? 0xFF3A3A4A : 0xFF262633);
        context.fill(x, y + height - 2, x + width, y + height, color.getAsInt());
        context.drawCenteredTextWithShadow(MinecraftClient.getInstance().textRenderer,
                getMessage(), x + width / 2, y + (height - 8) / 2, 0xFFFFFF);
    }

    @Override
    protected void appendClickableNarrations(NarrationMessageBuilder builder) {
        appendDefaultNarrations(builder);
    }
}
