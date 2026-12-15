package com.ingen.ingengenes.client.gui;

import net.minecraft.client.gui.screens.Screen;

/** Client-only helper used by tooltips (tooltips are only built on the client). */
public final class LabTooltipClient {
    private LabTooltipClient() {}

    public static boolean shiftDown() {
        return Screen.hasShiftDown();
    }
}
