package pl.autowystaw;

import net.minecraft.client.MinecraftClient;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.slot.SlotActionType;
import net.minecraft.text.Text;

/** Po kolei bierze wybrany przedmiot do reki i wpisuje komende sprzedazy. */
public class Seller {
    private enum State { IDLE, PREPARE, SEND, CHECK }

    private static final int MAX_FAILS = 3;

    // Ustawienia zapamietywane do wyjscia z gry
    public String price = "";
    public int delayTicks = 40;
    public ItemStack target = ItemStack.EMPTY;

    private State state = State.IDLE;
    private int wait;
    private int countBefore;
    private int fails;
    private int sold;

    public boolean isRunning() {
        return state != State.IDLE;
    }

    public void start(MinecraftClient client) {
        if (target.isEmpty() || !price.matches("\\d+([.,]\\d+)?[kKmM]?")) {
            message(client, "Wybierz przedmiot i wpisz poprawna cene.");
            return;
        }
        state = State.PREPARE;
        wait = 5;
        fails = 0;
        sold = 0;
    }

    public void stop(MinecraftClient client, String reason) {
        if (!isRunning()) return;
        state = State.IDLE;
        message(client, reason + " Wystawiono: " + sold);
    }

    public void reset() {
        state = State.IDLE;
    }

    public void tick(MinecraftClient client) {
        if (!isRunning()) return;
        if (client.player == null || client.interactionManager == null) {
            reset();
            return;
        }
        if (!client.player.isAlive()) {
            stop(client, "Przerwano (smierc).");
            return;
        }
        // Czekamy, gdy otwarte jest jakiekolwiek okno (czat, skrzynia, menu)
        if (client.currentScreen != null) return;
        if (wait > 0) {
            wait--;
            return;
        }

        PlayerInventory inventory = client.player.getInventory();
        ItemStack held = inventory.getStack(inventory.selectedSlot);

        switch (state) {
            case PREPARE -> prepare(client, inventory, held);
            case SEND -> {
                // Ostatnie sprawdzenie, zeby nie sprzedac czegos innego
                if (!matches(held)) {
                    state = State.PREPARE;
                    return;
                }
                countBefore = held.getCount();
                client.player.networkHandler.sendChatCommand("wystaw 1 " + price);
                state = State.CHECK;
                wait = delayTicks;
            }
            case CHECK -> {
                if (!matches(held) || held.getCount() < countBefore) {
                    sold++;
                    fails = 0;
                } else if (++fails >= MAX_FAILS) {
                    stop(client, "Serwer nie przyjmuje komendy (limit ofert? zla cena?).");
                    return;
                }
                state = State.PREPARE;
            }
            default -> { }
        }
    }

    private void prepare(MinecraftClient client, PlayerInventory inventory, ItemStack held) {
        if (matches(held)) {
            state = State.SEND;
            return;
        }
        // Najpierw hotbar (0-8)
        for (int i = 0; i < 9; i++) {
            if (matches(inventory.getStack(i))) {
                inventory.selectedSlot = i;
                state = State.SEND;
                wait = 5;
                return;
            }
        }
        // Potem reszta ekwipunku (9-35): zamiana z aktualnym slotem hotbara
        for (int i = 9; i < 36; i++) {
            if (matches(inventory.getStack(i))) {
                client.interactionManager.clickSlot(client.player.playerScreenHandler.syncId,
                        i, inventory.selectedSlot, SlotActionType.SWAP, client.player);
                state = State.SEND;
                wait = 5;
                return;
            }
        }
        stop(client, "Koniec przedmiotow.");
    }

    private boolean matches(ItemStack stack) {
        // Ten sam przedmiot, nazwa i enchanty
        return !stack.isEmpty() && ItemStack.areItemsAndComponentsEqual(stack, target);
    }

    private void message(MinecraftClient client, String text) {
        if (client.player != null) {
            client.player.sendMessage(Text.literal("[AutoWystaw] " + text), false);
        }
    }
}
