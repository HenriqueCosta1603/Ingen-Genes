package com.ingen.ingengenes.client.gui;

import com.ingen.ingengenes.tablet.TabletNetwork;
import dev.architectury.networking.NetworkManager;
import net.minecraft.client.Minecraft;

/** 2.0.72: what the client does with the answers of the tablet. Never loaded on a dedicated server. */
public final class TabletClient {
    private TabletClient() {}

    public static void registerReceivers() {
        NetworkManager.registerReceiver(NetworkManager.Side.S2C, TabletNetwork.Status.TYPE, TabletNetwork.Status.CODEC,
                (msg, context) -> context.queue(() -> {
                    TabletScreen screen = screen(msg.open());
                    if (screen != null) screen.show(msg.status(), msg.open());
                }));
        NetworkManager.registerReceiver(NetworkManager.Side.S2C, TabletNetwork.Nearby.TYPE, TabletNetwork.Nearby.CODEC,
                (msg, context) -> context.queue(() -> {
                    TabletScreen screen = screen(msg.open());
                    if (screen != null) screen.list(msg.lines(), msg.open());
                }));
    }

    /** The open tablet, or a new one when the item was just used. */
    private static TabletScreen screen(boolean open) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.screen instanceof TabletScreen s) return s;
        if (!open || mc.screen != null) return null;
        TabletScreen s = new TabletScreen();
        mc.setScreen(s);
        return s;
    }
}
