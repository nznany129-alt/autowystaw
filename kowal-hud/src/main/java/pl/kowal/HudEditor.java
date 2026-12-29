package pl.kowal;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.text.Text;

/** Przeciaganie elementow HUD myszka */
public class HudEditor extends Screen {
    private int dragged = -1;
    private int offsetX;
    private int offsetY;

    public HudEditor() {
        super(Text.literal("Kowal HUD"));
    }

    @Override
    protected void init() {
        addDrawableChild(ButtonWidget.builder(Text.literal("Zmien kolor"), b ->
                KowalHud.config.color = (KowalHud.config.color + 1) % (KowalHud.COLORS.length + 1)
        ).dimensions(width / 2 - 154, height - 30, 100, 20).build());
        addDrawableChild(ButtonWidget.builder(Text.literal("Reset"), b ->
                KowalHud.config = new KowalHud.Config()
        ).dimensions(width / 2 - 50, height - 30, 100, 20).build());
        addDrawableChild(ButtonWidget.builder(Text.literal("Gotowe"), b -> close()
        ).dimensions(width / 2 + 54, height - 30, 100, 20).build());
    }

    private int find(double mouseX, double mouseY) {
        for (int i = KowalHud.NAMES.length - 1; i >= 0; i--) {
            int x = KowalHud.config.x[i], y = KowalHud.config.y[i];
            if (mouseX >= x && mouseX < x + KowalHud.width(i) && mouseY >= y && mouseY < y + KowalHud.height(i)) {
                return i;
            }
        }
        return -1;
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (super.mouseClicked(mouseX, mouseY, button)) return true;
        int i = find(mouseX, mouseY);
        if (i < 0) return false;
        if (button == 1) {
            KowalHud.config.on[i] = !KowalHud.config.on[i];
        } else {
            dragged = i;
            offsetX = (int) mouseX - KowalHud.config.x[i];
            offsetY = (int) mouseY - KowalHud.config.y[i];
        }
        return true;
    }

    @Override
    public boolean mouseDragged(double mouseX, double mouseY, int button, double deltaX, double deltaY) {
        if (dragged < 0) return super.mouseDragged(mouseX, mouseY, button, deltaX, deltaY);
        KowalHud.config.x[dragged] = Math.max(0, Math.min(width - KowalHud.width(dragged), (int) mouseX - offsetX));
        KowalHud.config.y[dragged] = Math.max(0, Math.min(height - KowalHud.height(dragged), (int) mouseY - offsetY));
        return true;
    }

    @Override
    public boolean mouseReleased(double mouseX, double mouseY, int button) {
        dragged = -1;
        return super.mouseReleased(mouseX, mouseY, button);
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        super.render(context, mouseX, mouseY, delta);
        context.drawCenteredTextWithShadow(textRenderer, "Przeciagnij element. Prawy klik: wlacz / wylacz.",
                width / 2, height - 44, 0xFFFFFF);
        for (int i = 0; i < KowalHud.NAMES.length; i++) {
            int x = KowalHud.config.x[i], y = KowalHud.config.y[i];
            KowalHud.draw(context, client, i, x, y);
            if (!KowalHud.config.on[i]) {
                context.getMatrices().push();
                context.getMatrices().translate(0, 0, 300);
                context.fill(x, y, x + KowalHud.width(i), y + KowalHud.height(i), 0xC0000000);
                context.drawCenteredTextWithShadow(textRenderer, KowalHud.NAMES[i] + " OFF",
                        x + KowalHud.width(i) / 2, y + KowalHud.height(i) / 2 - 4, 0xFF7777);
                context.getMatrices().pop();
            }
        }
    }

    @Override
    public void removed() {
        KowalHud.save();
    }

    @Override
    public boolean shouldPause() {
        return false;
    }
}
