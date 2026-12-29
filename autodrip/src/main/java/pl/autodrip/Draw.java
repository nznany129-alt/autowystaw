package pl.autodrip;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.util.math.MathHelper;

/** Pomocnicze rysowanie */
public final class Draw {
    private Draw() {
    }

    /** Prostokat z zaokraglonymi rogami */
    public static void round(DrawContext context, int x, int y, int w, int h, int color) {
        context.fill(x + 3, y, x + w - 3, y + 1, color);
        context.fill(x + 1, y + 1, x + w - 1, y + 3, color);
        context.fill(x, y + 3, x + w, y + h - 3, color);
        context.fill(x + 1, y + h - 3, x + w - 1, y + h - 1, color);
        context.fill(x + 3, y + h - 1, x + w - 3, y + h, color);
    }

    public static int rainbow(float offset) {
        float hue = (System.currentTimeMillis() % 4000L) / 4000f + offset;
        return 0xFF000000 | MathHelper.hsvToRgb(hue - (float) Math.floor(hue), 0.7f, 1f);
    }
}
