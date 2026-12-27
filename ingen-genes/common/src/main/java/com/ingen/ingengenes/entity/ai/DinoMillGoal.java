package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * A living mill (Shantungosaurus, NewDinos.mills). A player hands it flowers, cane, pumpkins, melon, beetroot, cocoa or logs; it chews them and spits the paste out before the player: twice what the hands
 * would make of it, and paper out of logs. For five minutes after that it also picks up such things from the ground, so that one can throw it a heap.
 * Fact: about 1,500 teeth packed into four grinding blocks; duckbills ground up rotten wood, whose chips lie in their fossil dung (Chin 2007, 2017). That it gives anything back is made up.
 */
public class DinoMillGoal extends Goal {
    /** Things in one mouthful. */
    public static final int MOST = 8;
    private static final int MILL = DinoAnimations.BLEND + 60, SPIT = DinoAnimations.BLEND + 14, CLIP = DinoAnimations.BLEND + 34, SEE = 10;

    private enum Part { GO, MILL, SPIT }

    private final BaseDinoEntity dino;
    private Part part = Part.MILL;
    @Nullable
    private ItemEntity heap;
    private int ticks;
    private boolean over;

    public DinoMillGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    /** What its teeth are good for. */
    public static boolean grist(ItemStack stack) {
        return stack.is(ItemTags.LOGS) || stack.is(ItemTags.SMALL_FLOWERS) || stack.is(ItemTags.TALL_FLOWERS) || stack.is(Items.PINK_PETALS) || stack.is(Items.SUGAR_CANE) || stack.is(Items.PUMPKIN)
                || stack.is(Items.MELON_SLICE) || stack.is(Items.BEETROOT) || stack.is(Items.COCOA_BEANS);
    }

    /** Twice the plain recipe for one piece; three sheets of paper for a log. */
    private static ItemStack flour(ServerLevel level, ItemStack grist) {
        if (grist.is(ItemTags.LOGS)) return new ItemStack(Items.PAPER, 3 * grist.getCount());
        CraftingInput one = CraftingInput.of(1, 1, List.of(grist.copyWithCount(1)));
        ItemStack made = level.getRecipeManager().getRecipeFor(RecipeType.CRAFTING, one, level).map(r -> r.value().assemble(one, level.registryAccess())).orElse(ItemStack.EMPTY);
        return made.isEmpty() ? grist.copy() : made.copyWithCount(made.getCount() * 2 * grist.getCount());
    }

    private boolean fit() {
        return dino.isAlive() && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isDinoSleeping() && dino.getTarget() == null && !dino.isInLove();
    }

    @Override
    public boolean canUse() {
        if (!fit()) return false;
        if (!dino.gift().isEmpty()) {
            part = Part.MILL;
            return true;
        }
        if (!dino.milling() || (dino.tickCount + dino.getId()) % 10 != 0) return false;
        heap = null;
        double least = Double.MAX_VALUE;
        for (ItemEntity e : dino.level().getEntitiesOfClass(ItemEntity.class, dino.getBoundingBox().inflate(SEE, 3.0D, SEE), e -> e.isAlive() && e.onGround() && e.tickCount >= 30 && grist(e.getItem()))) {
            double d = e.distanceToSqr(dino);
            if (d < least) {
                least = d;
                heap = e;
            }
        }
        part = Part.GO;
        return heap != null;
    }

    @Override
    public boolean canContinueToUse() {
        return !over && fit();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        over = false;
        next(part);
    }

    @Override
    public void stop() {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        heap = null;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.MILL ? DinoAnimations.ACT_MILL : p == Part.SPIT ? DinoAnimations.ACT_SPIT : DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    @Override
    public void tick() {
        ticks++;
        if (!(dino.level() instanceof ServerLevel level)) return;
        switch (part) {
            case GO -> {
                if (heap == null || !heap.isAlive() || ticks > 200) {
                    over = true;
                    return;
                }
                face(heap.position());
                double far = Math.hypot(heap.getX() - dino.getX(), heap.getZ() - dino.getZ());
                if (far < snout() + 0.8D) { // the bill reaches it from here
                    ItemStack s = heap.getItem();
                    int n = Math.min(MOST, s.getCount());
                    dino.setGift(s.copyWithCount(n));
                    dino.take(heap, n);
                    ItemStack rest = s.copyWithCount(s.getCount() - n);
                    if (rest.isEmpty()) heap.discard();
                    else heap.setItem(rest);
                    dino.playSound(SoundEvents.CAMEL_EAT, 1.5F, 0.7F);
                    next(Part.MILL);
                } else if (ticks % 10 == 1) dino.getNavigation().moveTo(heap.getX(), heap.getY(), heap.getZ(), DinoSpecies.STROLL_MULT * 1.2D);
            }
            case MILL -> {
                Player near = level.getNearestPlayer(dino, 10.0D);
                if (near != null) face(near.position());
                if (ticks > DinoAnimations.BLEND && ticks % 10 == 0) {
                    dino.playSound(SoundEvents.GRINDSTONE_USE, 0.35F, 0.6F);
                    crumbs(level, dino.gift(), 5);
                }
                if (ticks >= MILL) next(Part.SPIT);
            }
            case SPIT -> {
                if (ticks == SPIT && !dino.gift().isEmpty()) {
                    ItemStack out = flour(level, dino.gift());
                    dino.setGift(ItemStack.EMPTY);
                    Player near = level.getNearestPlayer(dino, 10.0D);
                    Vec3 m = mouth(0.4D), way = near == null ? Vec3.directionFromRotation(0.0F, dino.getYRot()) : near.position().subtract(m).multiply(1.0D, 0.0D, 1.0D).normalize(); // towards who asked for it
                    crumbs(level, out, 12);
                    for (; !out.isEmpty(); ) {
                        ItemEntity e = new ItemEntity(level, m.x, m.y, m.z, out.split(Math.min(out.getCount(), out.getMaxStackSize())), way.x * 0.2D, 0.05D, way.z * 0.2D);
                        e.setDefaultPickUpDelay();
                        level.addFreshEntity(e);
                    }
                    dino.playSound(SoundEvents.LLAMA_SPIT, 1.6F, 0.5F);
                }
                if (ticks >= CLIP) over = true;
            }
        }
    }

    /** From its middle to the bill, grown up 5.6 m. */
    private double snout() {
        return 5.6D * dino.getScale() * dino.getAgeScale();
    }

    private Vec3 mouth(double high) {
        return dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(snout())).add(0.0D, high * dino.getBbHeight(), 0.0D);
    }

    private void crumbs(ServerLevel level, ItemStack of, int n) {
        if (of.isEmpty()) return;
        Vec3 m = mouth(part == Part.SPIT ? 0.3D : 0.5D);
        level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, of.copyWithCount(1)), m.x, m.y, m.z, n, 0.2D, 0.1D, 0.2D, 0.05D);
    }

    private void face(Vec3 to) {
        dino.getLookControl().setLookAt(to.x, to.y + 1.0D, to.z);
        double x = to.x - dino.getX(), z = to.z - dino.getZ();
        if (part == Part.GO || Math.hypot(x, z) < 1.5D) return;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(z, x) * Mth.RAD_TO_DEG) - 90.0F, 3.0F));
        dino.yBodyRot = dino.getYRot();
    }
}
