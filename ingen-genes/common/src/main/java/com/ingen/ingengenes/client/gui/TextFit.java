package com.ingen.ingengenes.client.gui;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;

import java.util.ArrayList;
import java.util.List;

/** 2.0.81: one-line labels that stay inside their box in every language: drawn smaller when too wide, cut only as a last resort. */
final class TextFit {
    private static final float SMALLEST = 0.5F;

    /** Marks that never start a line in Chinese and Japanese, and marks that never end one. */
    private static final String NOT_FIRST = "\u3001\u3002\uFF0C\uFF0E\uFF1A\uFF1B\uFF1F\uFF01\uFF09\uFF3D\u300D\u300F\u3011\u300B\u201D\u2019\u30FB\u30FC\u3005\u3041\u3043\u3045\u3047\u3049\u3063\u3083\u3085\u3087\u30A1\u30A3\u30A5\u30A7\u30A9\u30C3\u30E3\u30E5\u30E7\u00D7\u2026.,:;!?)%";
    private static final String NOT_LAST = "\uFF08\uFF3B\u300C\u300E\u3010\u300A\u201C\u2018(";

    private TextFit() {}

    /** Chinese or Japanese text: no spaces between the words, and glyphs too dense for the smallest sizes. */
    static boolean dense(Component text) {
        return text.getString().codePoints().anyMatch(TextFit::dense);
    }

    private static boolean dense(int c) {
        return c >= 0x2E80 && c <= 0x9FFF || c >= 0xFF00 && c <= 0xFF9F;
    }

    /**
     * For Chinese and Japanese, whose glyphs have 16 pixels in the height of 8: the nearest smaller scale that puts whole
     * pixels of the glyph on whole pixels of the screen, if that is still large enough to read.
     */
    static float crisp(float s) {
        double gui = net.minecraft.client.Minecraft.getInstance().getWindow().getGuiScale();
        float whole = (float) (2.0D * Math.floor(s * gui / 2.0D + 0.001D) / gui);
        return whole >= 0.6F ? whole : s;
    }

    /**
     * Lines of {@code text} no wider than {@code w}. The splitter of the game breaks at the last space, which leaves half
     * empty lines in Chinese and Japanese, and lets a line begin with a full stop: those texts are broken here.
     */
    static List<FormattedCharSequence> split(Font font, Component text, int w) {
        String all = text.getString();
        if (font.width(text) <= w && all.indexOf('\n') < 0 || !dense(text)) return font.split(text, w);
        List<FormattedCharSequence> lines = new ArrayList<>();
        for (String paragraph : all.split("\n", -1)) {
            String left = paragraph;
            while (font.width(left) > w) {
                int end = Math.max(1, font.plainSubstrByWidth(left, w).length());
                int cut = end;
                while (cut > 1 && !breaks(left, cut)) cut--;
                if (cut <= 1) cut = end;
                lines.add(FormattedCharSequence.forward(left.substring(0, cut).stripTrailing(), text.getStyle()));
                left = left.substring(cut).stripLeading();
            }
            lines.add(FormattedCharSequence.forward(left, text.getStyle()));
        }
        return lines;
    }

    private static boolean breaks(String s, int at) {
        char before = s.charAt(at - 1), after = s.charAt(at);
        if (NOT_FIRST.indexOf(after) >= 0 || NOT_LAST.indexOf(before) >= 0) return false;
        return before == ' ' || after == ' ' || dense(before) || dense(after); // never inside a word or number in Latin letters
    }

    /** Scale that makes {@code text} fit {@code w}, never above {@code scale}. */
    static float scale(Font font, Component text, float w, float scale) {
        return Math.max(SMALLEST, Math.min(scale, w / Math.max(1, font.width(text))));
    }

    static void line(GuiGraphics g, Font font, Component text, float x, float y, int w, int color) {
        line(g, font, text, x, y, w, 1.0F, color);
    }

    /** A smaller line keeps the middle of the line it replaces. */
    static void line(GuiGraphics g, Font font, Component text, float x, float y, int w, float scale, int color) {
        float s = scale(font, text, w, scale);
        g.pose().pushPose();
        g.pose().translate(x, y + (scale - s) * 4.0F, 0);
        g.pose().scale(s, s, 1.0F);
        if (font.width(text) * s <= w + 0.5F) g.drawString(font, text, 0, 0, color, false);
        else g.drawString(font, font.plainSubstrByWidth(text.getString(), Math.round(w / s) - font.width("\u2026")) + "\u2026", 0, 0, color, false);
        g.pose().popPose();
    }
}
