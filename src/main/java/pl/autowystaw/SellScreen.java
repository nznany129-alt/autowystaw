package pl.autowystaw;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.client.gui.widget.TextFieldWidget;
import net.minecraft.item.ItemStack;
import net.minecraft.text.Text;

public class SellScreen extends Screen {
    private static final int SLOT = 20;
    private final Seller seller = AutoWystaw.SELLER;
    private int left;
    private int top;

    public SellScreen() {
        super(Text.literal("AutoWystaw"));
    }

    @Override
    protected void init() {
        left = width / 2 - 100;
        top = height / 2 - 105;

        TextFieldWidget priceField = new TextFieldWidget(textRenderer, left + 60, top + 118, 140, 18, Text.literal("Cena"));
        priceField.setMaxLength(15);
        priceField.setText(seller.price);
        priceField.setChangedListener(value -> seller.price = value.trim());
        addDrawableChild(priceField);

        addDrawableChild(ButtonWidget.builder(delayText(), button -> {
            // 1 s -> 2 s -> 3 s -> 5 s -> 10 s
            seller.delayTicks = switch (seller.delayTicks) {
                case 20 -> 40;
                case 40 -> 60;
                case 60 -> 100;
                case 100 -> 200;
                default -> 20;
            };
            button.setMessage(delayText());
        }).dimensions(left, top + 142, 200, 20).build());

        addDrawableChild(ButtonWidget.builder(Text.literal("START"), button -> {
            close();
            seller.start(client);
        }).dimensions(left, top + 166, 98, 20).build());

        addDrawableChild(ButtonWidget.builder(Text.literal("STOP"), button ->
                seller.stop(client, "Zatrzymano.")
        ).dimensions(left + 102, top + 166, 98, 20).build());
    }

    private Text delayText() {
        return Text.literal("Odstep: " + seller.delayTicks / 20 + " s");
    }

    // Pozycja slotu ekwipunku na ekranie: 9-35 to trzy rzedy, 0-8 (hotbar) na dole
    private int slotX(int i) {
        return left + 10 + (i % 9) * SLOT;
    }

    private int slotY(int i) {
        return i < 9 ? top + 88 : top + 22 + (i / 9 - 1) * SLOT;
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        for (int i = 0; i < 36; i++) {
            int x = slotX(i), y = slotY(i);
            if (mouseX >= x && mouseX < x + 18 && mouseY >= y && mouseY < y + 18) {
                ItemStack stack = client.player.getInventory().getStack(i);
                if (!stack.isEmpty()) {
                    seller.stop(client, "Zmieniono przedmiot.");
                    seller.target = stack.copy();
                    return true;
                }
            }
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        super.render(context, mouseX, mouseY, delta);
        context.drawCenteredTextWithShadow(textRenderer, "AutoWystaw - kliknij przedmiot", width / 2, top + 6, 0xFFFFFF);

        for (int i = 0; i < 36; i++) {
            int x = slotX(i), y = slotY(i);
            ItemStack stack = client.player.getInventory().getStack(i);
            boolean selected = !seller.target.isEmpty() && ItemStack.areItemsAndComponentsEqual(stack, seller.target);
            context.fill(x, y, x + 18, y + 18, selected ? 0xFF2E9E44 : 0x80404040);
            context.drawItem(stack, x + 1, y + 1);
            context.drawStackOverlay(textRenderer, stack, x + 1, y + 1);
        }

        context.drawTextWithShadow(textRenderer, "Cena:", left + 10, top + 123, 0xFFFFFF);
    }

    @Override
    public boolean shouldPause() {
        return false;
    }
}
