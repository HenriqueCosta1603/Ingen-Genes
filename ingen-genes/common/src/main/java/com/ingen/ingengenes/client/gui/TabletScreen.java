package com.ingen.ingengenes.client.gui;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.ai.DinoTemperament;
import com.ingen.ingengenes.tablet.DinoStatus;
import com.ingen.ingengenes.tablet.DinoSurroundings;
import com.ingen.ingengenes.tablet.TabletNetwork;
import dev.architectury.networking.NetworkManager;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.TagKey;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import org.jetbrains.annotations.Nullable;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

/**
 * 2.0.72: screen of the field tablet. Left: the animal itself, live, and its mood. Right, in tabs: how it is doing and
 * what it needs now, its surroundings, its food, its record; and the list of the dinosaurs nearby.
 * The frame and the icons are textures/gui/tablet.png (scripts/machines/tablet.py).
 */
public class TabletScreen extends Screen {
    private static final ResourceLocation TEX = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/gui/tablet.png");
    private static final int W = 316, H = 212, RIM = 14;
    private static final int LEFT_W = 92;
    /** Text column on the right, inside the glass. */
    private static final int COL = RIM + LEFT_W + 8, COL_W = W - RIM - COL - 8;
    private static final int BODY_Y = RIM + 19, BODY_H = H - RIM - BODY_Y - 3;
    private static final int TEXT = 0xFFF0E6D2, SOFT = 0xFFB39C7D, TITLE = 0xFFE3B566, GOOD = 0xFFFFD75E, MID = 0xFFF08A30, BAD = 0xFFE04838, WATER = 0xFF4F9DF0;
    private static final String KEY = "gui.ingen_genes.dino_tablet.";
    /** An animal that has not answered for so long is gone or out of range. */
    private static final int LOST = 60;

    private static final int HEART = 0, MEAT = 1, DROP = 2, BALL = 3, HERD = 4, CLAWS = 5, TREE = 6, SKULL = 7, LENS = 8, CARD = 9, MOON = 10, YES = 11, NO = 12, SUN = 13;

    private enum Tab {
        STATUS(HEART), PLACE(TREE), FOOD(MEAT), RECORD(CARD), NEARBY(LENS);

        final int icon;

        Tab(int icon) {
            this.icon = icon;
        }
    }

    private Tab tab = Tab.STATUS;
    @Nullable
    private DinoStatus status;
    private List<DinoStatus.Line> lines = List.of();
    private boolean listed;
    private int sinceAnswer;
    private int ticks;
    private int scroll;
    private int contentH;
    private int left, top;
    /** Where the lines of the list were drawn, and the button of the record. */
    private int listY;
    private int buttonY = -1;
    @Nullable
    private List<Component> tip;

    public TabletScreen() {
        super(Component.translatable("item.ingen_genes.dino_tablet"));
    }

    // ------------------------------------------------------------------ data
    void show(DinoStatus now, boolean open) {
        if (open || status == null) {
            if (open) turnTo(Tab.STATUS);
        } else if (now.entity() != status.entity()) return; // late answer about another one
        status = now;
        sinceAnswer = 0;
    }

    void list(List<DinoStatus.Line> now, boolean open) {
        if (open) {
            status = null;
            turnTo(Tab.NEARBY);
        }
        lines = now;
        listed = true;
    }

    private void turnTo(Tab to) {
        tab = to;
        scroll = 0;
        buttonY = -1;
    }

    @Override
    public void tick() {
        ticks++;
        sinceAnswer++;
        if (ticks % 20 != 0) return;
        if (tab == Tab.NEARBY) NetworkManager.sendToServer(new TabletNetwork.Ask(TabletNetwork.LIST));
        else if (status != null) NetworkManager.sendToServer(new TabletNetwork.Ask(status.entity()));
    }

    @Nullable
    private BaseDinoEntity animal() {
        return status != null && minecraft != null && minecraft.level != null && minecraft.level.getEntity(status.entity()) instanceof BaseDinoEntity d ? d : null;
    }

    @Override
    protected void init() {
        left = (width - W) / 2;
        top = (height - H) / 2;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    // ------------------------------------------------------------------ input
    private void click() {
        if (minecraft != null) minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.UI_BUTTON_CLICK.value(), 1.4F, 0.2F));
    }

    private int tabX(Tab t) {
        return left + COL + t.ordinal() * 20;
    }

    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        if (button == 0) {
            for (Tab t : Tab.values()) {
                if (in(mx, my, tabX(t), top + RIM + 1, 18, 15) && (t == Tab.NEARBY || status != null)) {
                    if (t == Tab.NEARBY) NetworkManager.sendToServer(new TabletNetwork.Ask(TabletNetwork.LIST));
                    turnTo(t);
                    click();
                    return true;
                }
            }
            if (in(mx, my, left + COL, top + BODY_Y, COL_W, BODY_H)) {
                if (tab == Tab.NEARBY) {
                    int i = Mth.floor((my - listY) / LINE_H);
                    if (my >= listY && i < lines.size()) {
                        DinoStatus.Line l = lines.get(i);
                        status = null;
                        NetworkManager.sendToServer(new TabletNetwork.Ask(l.entity()));
                        turnTo(Tab.STATUS);
                        click();
                        return true;
                    }
                } else if (tab == Tab.RECORD && buttonY >= 0 && in(mx, my, left + COL, buttonY, COL_W - 6, 14) && animal() != null && minecraft != null) {
                    click();
                    minecraft.setScreen(new DinoInfoScreen(animal()));
                    return true;
                }
            }
        }
        return super.mouseClicked(mx, my, button);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double dx, double dy) {
        scroll = Mth.clamp(scroll - (int) Math.round(dy * 14), 0, Math.max(0, contentH - BODY_H));
        return true;
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (minecraft != null && minecraft.options.keyInventory.matches(key, scan)) {
            onClose();
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    private static boolean in(double mx, double my, int x, int y, int w, int h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    // ------------------------------------------------------------------ drawing
    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.renderBackground(g, mouseX, mouseY, partialTick);
        g.blit(TEX, left, top, 0, 0, W, H, 512, 256);
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        tip = null;
        renderLeft(g, partialTick);
        g.fill(left + RIM + LEFT_W + 3, top + RIM + 3, left + RIM + LEFT_W + 4, top + H - RIM - 3, 0xFF5E4527);
        renderTabs(g, mouseX, mouseY);

        int x = left + COL, y0 = top + BODY_Y;
        scroll = Mth.clamp(scroll, 0, Math.max(0, contentH - BODY_H));
        g.enableScissor(x - 2, y0, x + COL_W + 6, y0 + BODY_H);
        int y = y0 + 2 - scroll;
        boolean over = in(mouseX, mouseY, x, y0, COL_W + 4, BODY_H);
        int mx = over ? mouseX : -1000, my = over ? mouseY : -1000;
        int end;
        if (tab == Tab.NEARBY) end = renderNearby(g, x, y, mx, my);
        else if (status == null) end = wrap(g, tr("waiting"), x, y, COL_W, SOFT);
        else end = switch (tab) {
            case PLACE -> renderPlace(g, status, x, y);
            case FOOD -> renderFood(g, status, x, y, mx, my);
            case RECORD -> renderRecord(g, status, x, y, mx, my);
            default -> renderStatus(g, status, x, y, mx, my);
        };
        g.disableScissor();
        contentH = end - y + 4;
        if (contentH > BODY_H) {
            int bar = Math.max(12, BODY_H * BODY_H / contentH);
            int by = y0 + (BODY_H - bar) * scroll / (contentH - BODY_H);
            g.fill(x + COL_W + 3, y0, x + COL_W + 5, y0 + BODY_H, 0xFF2E2116);
            g.fill(x + COL_W + 3, by, x + COL_W + 5, by + bar, 0xFFB88A34);
        }
        if (tip != null) g.renderComponentTooltip(font, tip, mouseX, mouseY);
    }

    private void renderTabs(GuiGraphics g, int mouseX, int mouseY) {
        for (Tab t : Tab.values()) {
            int x = tabX(t), y = top + RIM + 1;
            boolean on = t == tab, usable = t == Tab.NEARBY || status != null;
            g.fill(x, y, x + 18, y + 15, on ? 0xFFB88A34 : 0xFF5E4527);
            g.fill(x + 1, y + 1, x + 17, y + (on ? 15 : 14), on ? 0xFF4A3418 : 0xFF241A10);
            if (!usable) g.setColor(0.4F, 0.4F, 0.4F, 1.0F);
            icon(g, t.icon, x + 4, y + 3);
            g.setColor(1.0F, 1.0F, 1.0F, 1.0F);
            if (in(mouseX, mouseY, x, y, 18, 15)) tip = List.of(tr("tab." + t.name().toLowerCase(java.util.Locale.ROOT)));
        }
        Component name = tr("tab." + tab.name().toLowerCase(java.util.Locale.ROOT));
        int free = left + COL + COL_W + 4 - tabX(Tab.NEARBY) - 22;
        TextFit.line(g, font, name, left + COL + COL_W + 4 - Math.min(free, font.width(name)), top + RIM + 5, free, TITLE);
    }

    /** The animal, turning slowly, its name, sex and age, what it is doing and its mood. */
    private void renderLeft(GuiGraphics g, float partialTick) {
        int x = left + RIM + 3, y = top + RIM + 3;
        g.fill(x, y, x + LEFT_W - 3, y + 76, 0xFF5E4527);
        g.fill(x + 1, y + 1, x + LEFT_W - 4, y + 75, 0xFF120D09);
        for (int i = 1; i < 5; i++) g.fill(x + 1, y + 15 * i, x + LEFT_W - 4, y + 15 * i + 1, 0xFF21180F);
        for (int i = 1; i < 6; i++) g.fill(x + 15 * i, y + 1, x + 15 * i + 1, y + 75, 0xFF21180F);
        int mid = x + (LEFT_W - 3) / 2;
        if (status == null) {
            icon(g, LENS, mid - 4, y + 33);
            wrap(g, tr("aim"), x, y + 82, LEFT_W - 4, SOFT);
            return;
        }
        BaseDinoEntity dino = animal();
        g.enableScissor(x + 1, y + 1, x + LEFT_W - 4, y + 75);
        if (dino != null) picture(g, dino, mid, y + 66, LEFT_W - 22, 60, (ticks + partialTick) * 0.02F);
        int sweep = y + 1 + (int) ((ticks + partialTick) * 1.2F % 74);
        g.pose().pushPose();
        g.pose().translate(0, 0, 400);
        g.fill(x + 1, sweep, x + LEFT_W - 4, sweep + 1, 0x40FFC060);
        g.pose().popPose();
        g.disableScissor();
        boolean lost = sinceAnswer > LOST;
        y += 80;
        TextFit.line(g, font, species(status.species()), x, y, LEFT_W - 6, TITLE); // 2.0.81: on one line, long names were broken in the middle
        y += 10;
        y = wrap(g, Component.literal(status.name() + " " + (status.male() ? "♂" : "♀") + " ").append(age()), x, y, LEFT_W - 4, TEXT);
        y = wrap(g, lost ? tr("lost") : tr("doing." + key(status.doing())), x, y, LEFT_W - 4, lost ? BAD : SOFT);
        // mood, at the bottom
        int by = top + H - RIM - 21;
        int face = status.happiness() >= 75 ? 0 : status.happiness() >= 55 ? 1 : status.happiness() >= 35 ? 2 : 3;
        g.blit(TEX, x, by, 320 + face * 16, 32, 13, 14, 512, 256);
        TextFit.line(g, font, tr("mood." + face), x + 17, by - 2, LEFT_W - 20, moodColor(face));
        bar(g, x + 17, by + 8, LEFT_W - 22, 5, status.happiness(), moodColor(face));
    }

    /** The living animal of the world, drawn with its own renderer; its angles are put back afterwards. */
    private void picture(GuiGraphics g, BaseDinoEntity dino, int x, int floor, int w, int h, float turn) {
        DinoSpecies spec = DinoSpecies.get(dino.speciesId());
        float size = Math.max(0.02F, dino.getAgeScale() * dino.getScale());
        float scale = (float) Math.min(w / (spec.lengthM() * size), h / (Math.max(spec.heightM(), dino.isDinoFlying() ? spec.lengthM() : 0.0D) * size * 1.1D));
        float body = dino.yBodyRot, bodyO = dino.yBodyRotO, head = dino.yHeadRot, headO = dino.yHeadRotO, yaw = dino.getYRot(), pitch = dino.getXRot(), pitchO = dino.xRotO;
        dino.yBodyRot = dino.yBodyRotO = dino.yHeadRot = dino.yHeadRotO = 180.0F;
        dino.setYRot(180.0F);
        dino.setXRot(0.0F);
        dino.xRotO = 0.0F;
        try {
            InventoryScreen.renderEntityInInventory(g, x, floor, scale, new Vector3f(), new Quaternionf().rotateZ((float) Math.PI).rotateX(-0.12F).rotateY(turn + 1.0F), null, dino);
        } finally {
            dino.yBodyRot = body;
            dino.yBodyRotO = bodyO;
            dino.yHeadRot = head;
            dino.yHeadRotO = headO;
            dino.setYRot(yaw);
            dino.setXRot(pitch);
            dino.xRotO = pitchO;
        }
    }

    // ------------------------------------------------------------------ tab: status
    private int renderStatus(GuiGraphics g, DinoStatus s, int x, int y, int mx, int my) {
        int life = Mth.ceil(100.0F * s.health() / Math.max(1, s.maxHealth()));
        y = need(g, HEART, "health", life, life + "%", RED_BAR, x, y, mx, my);
        if (in(mx, my, x, y - 12, COL_W, 11)) tip = lines(tr("bar.health.tip", s.health(), s.maxHealth()));
        y = need(g, MEAT, "food", s.food(), s.food() + "%", 0, x, y, mx, my);
        y = need(g, DROP, "water", s.water(), s.water() + "%", WATER, x, y, mx, my);
        y = need(g, BALL, "fun", s.fun(), s.fun() + "%", 0, x, y, mx, my);
        y = need(g, HERD, "company", s.company(), s.company() + "%", 0, x, y, mx, my);
        y = need(g, CLAWS, "aggression", s.aggression(), s.aggression() + "%", s.aggression() >= BaseDinoEntity.HUNTS_PLAYERS_FROM ? BAD : s.aggression() >= 50 ? MID : GOOD, x, y, mx, my);
        y = wrap(g, tr("stance." + key(s.stance())), x + 12, y, COL_W - 12, s.stance().ordinal() <= 1 ? BAD : SOFT) + 3;
        g.drawString(font, tr("needs"), x, y, TITLE, false);
        y += 11;
        for (DinoStatus.Advice a : s.advice()) {
            int c = a.need() == DinoStatus.Need.FINE ? GOOD : a.need().severity == 2 ? BAD : a.need().severity == 1 ? MID : SOFT;
            g.fill(x + 1, y + 2, x + 5, y + 6, c);
            y = wrap(g, advice(s, a), x + 9, y, COL_W - 9, a.need().severity == 0 ? SOFT : TEXT) + 2;
        }
        return y;
    }

    private static final int RED_BAR = 0xFFD8483C;

    /** One bar; colour 0 = by its value. */
    private int need(GuiGraphics g, int icon, String key, int value, String text, int color, int x, int y, int mx, int my) {
        icon(g, icon, x, y);
        TextFit.line(g, font, tr("bar." + key), x + 12, y + 1, 68, TEXT);
        int bx = x + 82, bw = COL_W - 82 - 34;
        bar(g, bx, y + 1, bw, 7, value, color != 0 ? color : value >= 60 ? GOOD : value >= 35 ? MID : BAD);
        g.drawString(font, text, x + COL_W - font.width(text), y + 1, SOFT, false);
        if (in(mx, my, x, y, COL_W, 11)) tip = lines(tr("bar." + key + ".tip"));
        return y + 12;
    }

    private Component advice(DinoStatus s, DinoStatus.Advice a) {
        String k = "need." + key(a.need());
        return switch (a.need()) {
            case THREAT -> tr(k, species(a.species()));
            case HUNGRY, STARVING, NO_FOOD -> tr(k, tr("feed." + key(diet(s))));
            case GROWING -> tr(k, s.growth());
            case ALONE -> tr(k, s.wantsMates());
            case FEW -> tr(k, s.mates(), s.wantsMates());
            default -> tr(k);
        };
    }

    // ------------------------------------------------------------------ tab: surroundings
    private int renderPlace(GuiGraphics g, DinoStatus s, int x, int y) {
        DinoTemperament temp = DinoTemperament.of(s.species());
        y = place(g, DROP, tr("place.water"), s.waterNear() ? 1 : 0, tr("place.water.d"), x, y);
        y = place(g, MEAT, tr("place.food"), s.foodNear() ? 1 : 0, tr("place.food." + key(temp.diet())), x, y);
        y = place(g, HERD, tr("place.company." + key(temp.social())), s.rival() ? 0 : s.mates() >= s.wantsMates() ? 1 : 0,
                s.rival() ? tr("place.rival") : tr("place.company.d", s.mates()), x, y);
        y = place(g, SKULL, tr("place.safe"), s.threat().isEmpty() ? 1 : 0, s.threat().isEmpty() ? tr("place.safe.d") : tr("place.threat", species(s.threat())), x, y);
        if (temp.playfulness() >= 10) y = place(g, BALL, tr("place.toys"), s.toysNear() ? 1 : 0, tr("place.toys.d"), x, y);
        for (DinoSurroundings.Extra e : s.looksFor()) {
            y = place(g, e == DinoSurroundings.Extra.SUN ? SUN : TREE, tr("extra." + key(e)), s.has(e) ? 1 : 0, tr("extra." + key(e) + ".d"), x, y);
        }
        y = place(g, MOON, tr("place.sleep"), -1, tr("sleep." + key(temp.activity())), x, y);
        if (s.territory() > 0) y = place(g, CLAWS, tr("place.territory", s.territory()), -1, tr("place.territory.d"), x, y);
        return y;
    }

    /** @param ok 1 there, 0 missing, -1 only information */
    private int place(GuiGraphics g, int icon, Component title, int ok, Component text, int x, int y) {
        icon(g, icon, x, y);
        if (ok >= 0) icon(g, ok == 1 ? YES : NO, x + COL_W - 9, y);
        y = wrap(g, title, x + 13, y + 1, COL_W - 26, ok == 0 ? MID : TEXT);
        return wrap(g, text, x + 13, y, COL_W - 26, SOFT) + 3;
    }

    // ------------------------------------------------------------------ tab: food
    private int renderFood(GuiGraphics g, DinoStatus s, int x, int y, int mx, int my) {
        DinoTemperament.Diet diet = diet(s);
        g.drawString(font, tr("diet." + key(diet)), x, y, TITLE, false);
        y += 11;
        y = wrap(g, s.food() <= 40 ? tr("food.hungry") : tr("food.in", time(s.hungryIn())), x, y, COL_W, s.food() <= 40 ? MID : TEXT);
        y = wrap(g, s.water() <= 50 ? tr("water.thirsty") : tr("water.in", time(s.thirstyIn())), x, y, COL_W, s.water() <= 50 ? MID : TEXT) + 4;
        g.drawString(font, tr("food.hand"), x, y, TITLE, false);
        y += 11;
        List<Item> items = food(diet);
        int per = COL_W / 18;
        for (int i = 0; i < items.size(); i++) {
            int ix = x + i % per * 18, iy = y + i / per * 18;
            g.fill(ix, iy, ix + 17, iy + 17, 0xFF5E4527);
            g.fill(ix + 1, iy + 1, ix + 16, iy + 16, 0xFF120D09);
            ItemStack stack = new ItemStack(items.get(i));
            g.renderItem(stack, ix, iy);
            if (in(mx, my, ix, iy, 17, 17)) tip = List.of(stack.getHoverName());
        }
        y += (items.size() + per - 1) / per * 18 + 4;
        g.drawString(font, tr("food.alone"), x, y, TITLE, false);
        return wrap(g, finds(s), x, y + 11, COL_W, TEXT) + 2;
    }

    /** How it feeds itself, by what its goals do. */
    private Component finds(DinoStatus s) {
        String id = s.species();
        DinoTemperament temp = DinoTemperament.of(id);
        MutableComponent text = Component.empty();
        if (NewDinos.ferns(id)) text.append(tr("finds.ferns"));
        else if (NewDinos.cranes(id)) text.append(tr("finds.treetops"));
        else if (NewDinos.prunes(id)) text.append(tr("finds.branches"));
        else if (NewDinos.termites(id) > 0.0D) text.append(tr("finds.termites"));
        else if (temp.eatsPlants()) text.append(tr("finds.plants"));
        if (temp.hunt() == DinoTemperament.Hunt.FISHER || NewDinos.dredges(id)) text.append(space(text)).append(tr("finds.fish"));
        else if (temp.hunts()) text.append(space(text)).append(tr("finds.hunt." + key(temp.hunt())));
        if (temp.diet() != DinoTemperament.Diet.HERBIVORE) text.append(space(text)).append(tr("finds.carcass"));
        return text.append(space(text)).append(tr("finds.dropped"));
    }

    private static String space(Component before) {
        return before.getString().isEmpty() || before.getString().endsWith("\u3002") ? "" : " "; // no spaces after a Chinese or Japanese full stop
    }

    private static List<Item> food(DinoTemperament.Diet diet) {
        List<Item> items = new ArrayList<>();
        String[] tags = switch (diet) {
            case CARNIVORE -> new String[]{"carnivore_food"};
            case PISCIVORE -> new String[]{"piscivore_food"};
            case OMNIVORE -> new String[]{"carnivore_food", "herbivore_food"};
            case HERBIVORE -> new String[]{"herbivore_food"};
        };
        for (String t : tags) {
            BuiltInRegistries.ITEM.getTag(TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, t)))
                    .ifPresent(set -> set.forEach(h -> items.add(h.value())));
        }
        return items;
    }

    private static DinoTemperament.Diet diet(DinoStatus s) {
        return DinoTemperament.of(s.species()).diet();
    }

    private Component time(int seconds) {
        return seconds < 90 ? tr("time.soon") : seconds < 3600 ? tr("time.min", Math.round(seconds / 60.0F)) : tr("time.hours", String.format(java.util.Locale.ROOT, "%.1f", seconds / 3600.0F));
    }

    // ------------------------------------------------------------------ tab: record
    private int renderRecord(GuiGraphics g, DinoStatus s, int x, int y, int mx, int my) {
        y = wrap(g, Component.translatable("guide.ingen_genes.species." + s.species() + ".info"), x, y, COL_W, TITLE);
        y = wrap(g, Component.translatable("guide.ingen_genes.species." + s.species() + ".desc"), x, y, COL_W, TEXT) + 4;
        DinoSpecies spec = DinoSpecies.get(s.species());
        y = wrap(g, tr("record.size", number(spec.lengthM()), number(spec.heightM()), Math.round(spec.massKg())), x, y, COL_W, SOFT);
        BaseDinoEntity dino = animal();
        buttonY = -1;
        if (dino == null) return y;
        y = wrap(g, Component.translatable("gui.ingen_genes.dino_info.race", Component.translatable("race.ingen_genes." + dino.getVariant().getKey())), x, y, COL_W, SOFT);
        y = wrap(g, Component.translatable("gui.ingen_genes.dino_info.mutation", dino.getMutation().describe()), x, y, COL_W, SOFT) + 3;
        if (!dino.extraGenes().isEmpty()) { // 2.0.75
            y = wrap(g, Component.translatable("tooltip.ingen_genes.extra_genes", dino.extraGenes().size(), com.ingen.ingengenes.genetics.ExtraGenes.SAFE), x, y, COL_W, TITLE);
            for (var gene : dino.extraGenes()) {
                y = wrap(g, gene.line(), x, y, COL_W, TEXT);
                y = wrap(g, gene.description(), x, y, COL_W, SOFT);
            }
            y += 3;
        }
        buttonY = y;
        boolean over = in(mx, my, x, y, COL_W - 6, 14);
        g.fill(x, y, x + COL_W - 6, y + 14, over ? 0xFFF0C860 : 0xFFB88A34);
        g.fill(x + 1, y + 1, x + COL_W - 7, y + 13, over ? 0xFF6B4A20 : 0xFF4A3418);
        Component label = tr("record.genes");
        int lw = Math.min(COL_W - 10, font.width(label));
        TextFit.line(g, font, label, x + (COL_W - 6 - lw) / 2.0F, y + 3, lw, TEXT);
        return y + 16;
    }

    private static String number(double v) {
        return v == Math.rint(v) ? String.valueOf((int) v) : String.valueOf(v);
    }

    // ------------------------------------------------------------------ tab: nearby
    private static final int LINE_H = 22;

    private int renderNearby(GuiGraphics g, int x, int y, int mx, int my) {
        listY = y;
        if (lines.isEmpty()) return wrap(g, tr(listed ? "nearby.none" : "waiting"), x, y, COL_W, SOFT);
        for (DinoStatus.Line l : lines) {
            if (in(mx, my, x, y, COL_W, LINE_H - 1)) g.fill(x - 1, y, x + COL_W + 1, y + LINE_H - 1, 0xFF4A3418);
            int c = l.severity() == 2 ? BAD : l.severity() == 1 ? MID : GOOD;
            g.fill(x + 1, y + 1, x + 4, y + LINE_H - 2, c);
            String far = l.distance() + " m";
            Component name = species(l.species()).append(" " + l.name() + " " + (l.male() ? "♂" : "♀"));
            g.drawString(font, cut(name, COL_W - 12 - font.width(far)), x + 8, y + 2, TEXT, false);
            g.drawString(font, far, x + COL_W - font.width(far), y + 2, SOFT, false);
            Component state = l.need() == DinoStatus.Need.THREAT ? tr("short.threat", species(l.other())) : tr("short." + key(l.need()));
            g.drawString(font, cut(state, COL_W - 10), x + 8, y + 11, c, false);
            y += LINE_H;
        }
        return y;
    }

    // ------------------------------------------------------------------ helpers
    private FormattedCharSequence cut(Component text, int w) {
        if (font.width(text) <= w) return text.getVisualOrderText();
        return FormattedCharSequence.forward(font.plainSubstrByWidth(text.getString(), w - font.width("…")) + "…", net.minecraft.network.chat.Style.EMPTY);
    }

    private static MutableComponent tr(String key, Object... args) {
        return Component.translatable(KEY + key, args);
    }

    private static String key(Enum<?> e) {
        return e.name().toLowerCase(java.util.Locale.ROOT);
    }

    private static MutableComponent species(String id) {
        return Component.translatable("entity.ingen_genes." + id);
    }

    private Component age() {
        int g = status == null ? 100 : status.growth();
        return g >= 100 ? tr("adult") : tr(g < 50 ? "hatchling" : "young", g);
    }

    private static int moodColor(int face) {
        return face == 0 ? GOOD : face == 1 ? 0xFFECD696 : face == 2 ? MID : BAD;
    }

    private static void icon(GuiGraphics g, int i, int x, int y) {
        g.blit(TEX, x, y, 320 + i * 10, 0, 9, 9, 512, 256);
    }

    private static void bar(GuiGraphics g, int x, int y, int w, int h, int value, int color) {
        g.fill(x, y, x + w, y + h, 0xFF5E4527);
        g.fill(x + 1, y + 1, x + w - 1, y + h - 1, 0xFF120D09);
        int n = Math.round((w - 2) * Mth.clamp(value, 0, 100) / 100.0F);
        g.fill(x + 1, y + 1, x + 1 + n, y + h - 1, color);
        if (n > 0 && h > 5) g.fill(x + 1, y + 1, x + 1 + n, y + 2, 0x50FFFFFF);
        for (int i = x + 8; i < x + w - 1; i += 7) g.fill(i, y + 1, i + 1, y + h - 1, 0x60000000);
    }

    /** Draws the text broken into lines and returns the y below it. */
    private int wrap(GuiGraphics g, Component text, int x, int y, int w, int color) {
        for (FormattedCharSequence line : TextFit.split(font, text, w)) {
            g.drawString(font, line, x, y, color, false);
            y += 10;
        }
        return y;
    }

    private List<Component> lines(Component text) {
        List<Component> list = new ArrayList<>();
        font.getSplitter().splitLines(text, 170, net.minecraft.network.chat.Style.EMPTY).forEach(t -> list.add(Component.literal(t.getString())));
        return list;
    }
}
