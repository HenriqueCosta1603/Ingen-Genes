package com.ingen.ingengenes.neoforge.zzdev;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import net.minecraft.client.*;
import net.minecraft.client.gui.screens.*;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.level.*;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.presets.*;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;

@EventBusSubscriber(modid = InGenGenes.MOD_ID, value = Dist.CLIENT)
public class DevShots {
    static void srv() { var m = Minecraft.getInstance(); var sv = m.getSingleplayerServer(); if (sv != null) sv.execute(() -> sv.getPlayerList().getPlayers().forEach(p -> p.setSprinting(true))); }
    static Screen guide; static int t = -1; static boolean asked;
    static void cmd(String... cs) {
        MinecraftServer s = Minecraft.getInstance().getSingleplayerServer();
        s.execute(() -> { for (String c : cs) s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withSuppressedOutput(), c); });
    }
    static void shot(String n) {
        Minecraft mc = Minecraft.getInstance();
        Screenshot.grab(mc.gameDirectory, n + ".png", mc.getMainRenderTarget(), c -> {});
    }
    static void log(String w) {
        MinecraftServer s = Minecraft.getInstance().getSingleplayerServer();
        s.execute(() -> { for (var e : s.overworld().getAllEntities()) if (e instanceof BaseDinoEntity d)
            InGenGenes.LOGGER.info("DEVTEST t{} {} {} act={} hp={}/{} hunger={} yaw={} body={} head={} bleed={} slow={} expelled={} growth={} awed={} act={} target={} pos={} box={}x{}", t, w, d.speciesId(), d.dinoAction(), d.getHealth(), d.getMaxHealth(), d.hunger(), (int) d.getYRot(), (int) d.yBodyRot, (int) d.yHeadRot, d.hasEffect(net.minecraft.core.registries.BuiltInRegistries.MOB_EFFECT.wrapAsHolder(com.ingen.ingengenes.registry.ModRegistries.BLEEDING.get())), d.hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN), d.expelledTicks(), d.growth(), d.isAwed(), d.dinoAction(),
                d.getTarget() == null ? "-" : d.getTarget().getType().toShortString(), d.position(), d.getBbWidth(), d.getBbHeight()); });
    }
    /** camera (feet) looking at a point */
    static String cam(double x, double y, double z, double a, double b, double c) { return String.format(java.util.Locale.ROOT, "tp @p %.2f %.2f %.2f facing %.2f %.2f %.2f", x, y - 60, z, a, b - 61.62, c); }
    static final String TH = "ingen_genes:dicraeosaurus", KILL = "kill @e[type=!player]";

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post ev) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            if (!asked && mc.screen instanceof TitleScreen && mc.getOverlay() == null) {
                asked = true;
                GameRules r = new GameRules();
                mc.createWorldOpenFlows().createFreshLevel("dev" + System.currentTimeMillis(), new LevelSettings("dev", GameType.CREATIVE, false, Difficulty.NORMAL, true, r, WorldDataConfiguration.DEFAULT),
                    new WorldOptions(1L, false, false), a -> a.registryOrThrow(Registries.WORLD_PRESET).getHolderOrThrow(WorldPresets.FLAT).value().createWorldDimensions(), mc.screen);
            }
            return;
        }
        if (mc.player == null || mc.screen instanceof ReceivingLevelScreen) return;
        t++;
        if (mc.screen != null && mc.screen != guide) mc.setScreen(null);
        mc.options.pauseOnLostFocus = false;
        mc.options.hideGui = true; mc.options.renderDistance().set(8);
        if (t == 10) cmd("gamerule doMobSpawning false", "gamerule doDaylightCycle false", "time set 3000", "weather clear 999999", "gamerule sendCommandFeedback false", "gamemode spectator @p", "tp @p 0 -58 0", KILL);

        String ONE = "@e[type=" + TH + ",tag=a,limit=1]";
        if (t == 40) { mc.options.fov().set(50); cmd("gamemode spectator @p", "time set 2500", "gamerule doMobSpawning false", "gamerule randomTickSpeed 0", "weather clear 99999");
            mc.options.fov().set(60); for (int k = 0; k < 3; k++) cmd("summon " + TH + " " + (k * 11 - 11) + " -60 " + (-k) + " {NoAI:1b,Rotation:[40f,0f],InGenMale:1b,InGenVariant:" + (k == 0 ? 1 : k == 1 ? 0 : 2) + "}", "summon " + TH + " " + (k * 11 - 4) + " -60 " + (-12 - k) + " {NoAI:1b,Rotation:[40f,0f],InGenMale:0b,InGenVariant:" + (k == 0 ? 1 : k == 1 ? 0 : 2) + "}");
            cmd("summon " + TH + " -8 -60 10 {NoAI:1b,Rotation:[40f,0f],InGenMale:1b,InGenGrowth:0.12f,InGenVariant:1}", cam(-9, 3.4, 21, -1.5, 1.2, -3)); }
        if (t == 90) { shot("1_familia"); log("1"); }
        if (t == 95) cmd(cam(-18.2, 1.2, 6.6, -14.0, 2.6, 3.4)); if (t == 105) shot("1_cabeca"); if (t == 107) cmd("tp @e[type=!player] 0 -200 0", "kill @e[type=!player]");
        if (t == 118) { cmd("tp @e[type=!player] 0 -200 0", "kill @e[type=!player]", "summon " + TH + " 0 -60 -60 {NoAI:1b,Rotation:[-90f,0f],InGenMale:1b,InGenVariant:1}", "summon villager 7.2 -60 -58.8 {NoAI:1b,Rotation:[0f,0f]}", cam(-1, 1.2, -46.6, -1, 1.7, -60)); for (int k = 0; k < 30; k++) cmd("setblock " + (k - 14) + " -61 -57 minecraft:" + (k % 2 == 0 ? "white" : "black") + "_concrete"); }
        if (t == 128) shot("1_escala");
        if (t == 130) { cmd("tp @e[type=!player] 0 -200 0", "kill @e[type=!player]"); for (int k = 0; k < 4; k++) cmd("summon " + TH + " " + new String[]{"-10", "-7", "-1.6", "7"}[k] + " -60 -60 {NoAI:1b,Rotation:[-40f,0f],InGenMale:1b,InGenVariant:1,InGenGrowth:" + new String[]{"0.05f", "0.3f", "0.6f", "1f"}[k] + "}"); cmd(cam(-1, 2.4, -42, -1, 1.2, -60)); }
        if (t == 140) shot("1_idades"); if (t == 142) cmd("tp @e[type=!player] 0 -200 0", "kill @e[type=!player]");
        if (t == 150) { cmd("gamerule doMobSpawning false", "gamerule randomTickSpeed 0"); cmd("tp @e[type=!player] 0 -200 0", "kill @e[type=!player]", "kill @e[type=item]", "fill -30 -60 -30 30 -46 30 air", "fill -30 -61 -30 30 -61 30 grass_block", "weather clear 99999", "time set 11300", "difficulty normal", "effect clear @p", "gamemode creative @p", "clear @p", "kill @e[type=item]", "kill @e[type=armor_stand]", "fill -30 -60 -30 30 -53 30 air", "fill -30 -61 -30 30 -61 30 grass_block", "give @p torch 4", "summon " + TH + " 0 -60 -2 {Tags:[\"a\"],InGenHunger:10f,InGenThirst:5f,InGenMale:1b,InGenVariant:1,InGenGrowth:1f,Rotation:[0f,0f]}"); } if (t == 160) { MinecraftServer sv = Minecraft.getInstance().getSingleplayerServer(); sv.execute(() -> { var pl = sv.getPlayerList().getPlayers().get(0); for (var e : sv.overworld().getAllEntities()) if (e instanceof BaseDinoEntity d && d.getTags().contains("a")) { InGenGenes.LOGGER.info("DEVTEST CLICK " + d.mobInteract(pl, net.minecraft.world.InteractionHand.MAIN_HAND)); } pl.getInventory().clearContent(); pl.setGameMode(net.minecraft.world.level.GameType.SPECTATOR); }); } if (t == 1490 && System.getProperty("rr") == null) { System.setProperty("rr", "1"); t = 900; }
        if (t == 1500) { cmd("tp @e[type=!player] 0 -200 0", "kill @e[type=!player]", "kill @e[type=item]", "fill -30 -60 -30 30 -46 30 air", "fill -30 -61 -30 30 -61 30 grass_block", "weather clear 99999", "time set 11300", "difficulty normal", "effect clear @p", "gamemode creative @p", "clear @p", "kill @e[type=item]", "kill @e[type=armor_stand]", "fill -30 -60 -30 30 -53 30 air", "fill -30 -61 -30 30 -61 30 grass_block", "fill -30 -61 -30 30 -61 30 glass", "fill 5 -60 4 13 -57 12 stone_bricks", "fill 6 -60 5 12 -57 11 air", "fill 6 -61 5 12 -61 11 grass_block", "give @p soul_torch 3", "summon " + TH + " -3 -60 -3 {Tags:[\"a\"],InGenHunger:10f,InGenThirst:5f,InGenMale:1b,InGenVariant:0,InGenGrowth:1f,Rotation:[0f,0f]}"); } if (t == 1512) { MinecraftServer sv = Minecraft.getInstance().getSingleplayerServer(); sv.execute(() -> { var pl = sv.getPlayerList().getPlayers().get(0); for (var e : sv.overworld().getAllEntities()) if (e instanceof BaseDinoEntity d && d.getTags().contains("a")) { InGenGenes.LOGGER.info("DEVTEST CLICK " + d.mobInteract(pl, net.minecraft.world.InteractionHand.MAIN_HAND)); } pl.getInventory().clearContent(); pl.setGameMode(net.minecraft.world.level.GameType.SPECTATOR); }); } if (t == 1790) t = 1799; if (t == 1800) { cmd("tp @e[type=!player] 0 -200 0", "kill @e[type=!player]", "kill @e[type=item]", "fill -30 -60 -30 30 -46 30 air", "fill -30 -61 -30 30 -61 30 grass_block", "weather clear 99999", "time set 11300", "difficulty normal", "effect clear @p", "gamemode creative @p", "clear @p", "kill @e[type=item]", "kill @e[type=armor_stand]", "fill -30 -60 -30 30 -53 30 air", "fill -30 -61 -30 30 -61 30 grass_block", "give @p torch 12", "summon " + TH + " 0 -60 -2 {Tags:[\"a\"],InGenHunger:10f,InGenThirst:5f,InGenMale:0b,InGenVariant:2,InGenGrowth:1f,Rotation:[0f,0f]}"); } if (t == 1812) { MinecraftServer sv = Minecraft.getInstance().getSingleplayerServer(); sv.execute(() -> { var pl = sv.getPlayerList().getPlayers().get(0); for (var e : sv.overworld().getAllEntities()) if (e instanceof BaseDinoEntity d && d.getTags().contains("a")) { InGenGenes.LOGGER.info("DEVTEST CLICK " + d.mobInteract(pl, net.minecraft.world.InteractionHand.MAIN_HAND)); } pl.getInventory().clearContent(); pl.setGameMode(net.minecraft.world.level.GameType.SPECTATOR); }); } if (t == 1960) { MinecraftServer sv = Minecraft.getInstance().getSingleplayerServer(); sv.execute(() -> { for (var e : sv.overworld().getAllEntities()) if (e instanceof BaseDinoEntity d && d.getTags().contains("a")) { d.hurt(sv.overworld().damageSources().generic(), 3f); InGenGenes.LOGGER.info("DEVTEST CLICK hurt"); } }); } if (t == 2100) t = 2399;
        if (t == 2400) { cmd("tp @e[type=!player] 0 -200 0", "kill @e[type=!player]", "kill @e[type=item]", "fill -30 -60 -30 30 -46 30 air", "fill -30 -61 -30 30 -61 30 grass_block", "weather clear 99999", "time set 11300", "difficulty normal", "effect clear @p", "gamemode creative @p", "clear @p", "kill @e[type=item]", "kill @e[type=armor_stand]", "fill -30 -60 -30 30 -53 30 air", "fill -30 -61 -30 30 -61 30 grass_block", "gamemode spectator @p", "summon " + TH + " 0 -60 -9 {Tags:[\"a\"],InLove:600,InGenHunger:10f,InGenThirst:5f,InGenMale:1b,InGenVariant:1,InGenGrowth:1f,Rotation:[0f,0f]}", "summon " + TH + " 1 -60 9 {Tags:[\"c\"],InLove:600,InGenHunger:10f,InGenThirst:5f,InGenMale:0b,InGenVariant:1,InGenGrowth:1f,Rotation:[180f,0f]}"); } if (t == 2404) cmd(cam(15, 2.6, 5, 0, 1.4, 0)); if (t == 2780 && System.getProperty("rq") == null) { System.setProperty("rq", "1"); t = 2440; } if (t == 2790) t = 2299;
        if (t > 150 && t < 3000 && t % 5 == 0) { { MinecraftServer sv = Minecraft.getInstance().getSingleplayerServer(); final int tt = t; sv.execute(() -> { StringBuilder o = new StringBuilder("DEVTEST t" + tt + (sv.getPlayerList().getPlayers().get(0).hasEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SPEED) ? "SPEEDY" : "")); BaseDinoEntity foe = null; for (var e : sv.overworld().getAllEntities()) if (e instanceof BaseDinoEntity d && d.speciesId().equals("allosaurus")) foe = d; for (var e : sv.overworld().getAllEntities()) if (e instanceof BaseDinoEntity d && d.getY() > -70) { String gg = ""; try { var f = net.minecraft.world.entity.Mob.class.getDeclaredField("goalSelector"); f.setAccessible(true); for (var g : ((net.minecraft.world.entity.ai.goal.GoalSelector) f.get(d)).getAvailableGoals()) if (g.isRunning()) gg += g.getGoal().getClass().getSimpleName().replace("Dino", "").replace("Goal", "") + ","; } catch (Exception x) { } var pl = sv.getPlayerList().getPlayers().get(0); if (o.length() < 20) o.append(String.format(" P %.1f %.1f", pl.getX(), pl.getZ())); o.append(String.format(" | %s%s %.1f %.1f act%d hp%.0f hung%.0f y%.0f tgt%s exp%s %s %s", d.speciesId().substring(0, 4), d.getTags(), d.getX(), d.getZ(), d.dinoAction(), d.getHealth(), d.hunger(), d.yBodyRot, d.getTarget() == null ? "-" : "Y", "", (" h" + (int) d.hunger() + (d.gift().isEmpty() ? "" : " GIFT") + " hp" + (int) d.getHealth()) + (d.getDeltaMovement().horizontalDistance() > .1 ? "run" : ""), gg)); } for (var n : com.ingen.ingengenes.nest.DinoNesting.around(sv.overworld(), new net.minecraft.core.BlockPos(0, -60, 0), 40, true)) o.append(" # NEST " + n.getBlockPos().toShortString() + " n" + n.count() + " warm" + n.warm() + " heated" + n.heated() + " " + n.percent() + "%"); for (var q : sv.overworld().getAllEntities()) if (q instanceof net.minecraft.world.entity.item.ItemEntity ie) o.append(" [" + ie.getItem().getItem() + String.format(" %.1f %.1f]", ie.getX(), ie.getZ())); o.append(" INV " + sv.getPlayerList().getPlayers().get(0).getInventory().items.stream().filter(z -> !z.isEmpty()).map(z -> z.toString()).toList()); for (var e : sv.overworld().getAllEntities()) if (e instanceof net.minecraft.world.entity.LivingEntity v && !(e instanceof BaseDinoEntity) && e.getY() > -70 && v instanceof net.minecraft.world.entity.LivingEntity) o.append(String.format(" * %s %.1f %.2f %.1f hp%.0f%s", e.getType().toShortString(), e.getX(), e.getY() + 60, e.getZ(), v.getHealth(), e.getVehicle() != null ? " HELD" : "")); int up = 0, down = 0, sap = 0; for (var p : net.minecraft.core.BlockPos.betweenClosed(-20, -60, -20, 20, -51, 20)) { var b = sv.overworld().getBlockState(p); if (b.is(net.minecraft.tags.BlockTags.SAPLINGS)) sap++; if (b.is(net.minecraft.tags.BlockTags.LOGS)) { if (b.getValue(net.minecraft.world.level.block.RotatedPillarBlock.AXIS) == net.minecraft.core.Direction.Axis.Y) up++; else down++; } } o.insert(o.indexOf(" P "), " WOOD" + up + "/" + down + " sap" + sap); for (var e : sv.overworld().getAllEntities()) if (e instanceof net.minecraft.world.entity.vehicle.AbstractMinecart c && c.getY() > -70) o.insert(o.indexOf(" P "), String.format(" CART %.1f %.2f %.1f v%.2f %s", c.getX(), c.getY() + 60, c.getZ(), c.getDeltaMovement().horizontalDistance(), c.isVehicle())); InGenGenes.LOGGER.info(o.toString()); }); } } if (t > 160 && t < 2300 && t % 40 == 0) { int n = 0, dk = 0, it = 0; for (int x = -24; x <= 24; x++) for (int z = -24; z <= 24; z++) { var p = new net.minecraft.core.BlockPos(x, -60, z); var b = mc.level.getBlockState(p); if (b.is(net.minecraft.world.level.block.Blocks.TORCH) || b.is(net.minecraft.world.level.block.Blocks.SOUL_TORCH)) n++; else if (b.isAir() && mc.level.getBrightness(net.minecraft.world.level.LightLayer.BLOCK, p) == 0) dk++; } for (var e : mc.level.entitiesForRendering()) if (e instanceof net.minecraft.world.entity.item.ItemEntity i) it += i.getItem().getCount(); InGenGenes.LOGGER.info("DEVTEST CLICK t" + t + " torches " + n + " dark " + dk + " items " + it); }
        if (t > 164 && t < 2300 && t % 4 == 0) { for (var e : mc.level.entitiesForRendering()) if (e instanceof BaseDinoEntity d && d.isMale() | true && d.getY() > -70) { double a = Math.toRadians(d.yBodyRot), fx = -Math.sin(a), fz = Math.cos(a); cmd(cam(d.getX() + fx * 7.5 - fz * 9, 1.6, d.getZ() + fz * 7.5 + fx * 9, d.getX() + fx * 2.2, 1.3, d.getZ() + fz * 2.2)); break; } }
        if (t > 160 && t < 1490 && t % 6 == 1) shot("2_tocha_" + (System.getProperty("rr") == null ? "" : "9") + t);
        if (t > 1500 && t < 1790 && t % 20 == 1) shot("3_muro_" + t);
        if (t > 2400 && t < 2790 && t % 20 == 3) shot("5_namoro_" + t);
        if (t == 2300) { InGenGenes.LOGGER.info("DEVTEST END"); mc.stop(); }
        if (t == 9580) { InGenGenes.LOGGER.info("DEVTEST END"); mc.stop(); }
    }
}
