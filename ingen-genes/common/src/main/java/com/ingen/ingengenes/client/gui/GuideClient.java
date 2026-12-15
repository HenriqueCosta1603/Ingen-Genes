package com.ingen.ingengenes.client.gui;

import net.minecraft.client.Minecraft;

/** Client-only entry point, kept in its own class so common code never loads client classes on a server. */
public final class GuideClient {
    private GuideClient() {}

    public static void openGuide() {
        Minecraft.getInstance().setScreen(new FieldGuideScreen());
    }

    /** 2.0.13: opens the guide with the fossil catalogue stored in this book. */
    public static void openGuide(com.ingen.ingengenes.lab.CatalogData catalog) {
        Minecraft.getInstance().setScreen(new FieldGuideScreen(catalog));
    }

    /** 2.0.12: record of one dinosaur (genes and parents). */
    public static void openDinoInfo(com.ingen.ingengenes.entity.BaseDinoEntity dino) {
        Minecraft.getInstance().setScreen(new DinoInfoScreen(dino));
    }
}
