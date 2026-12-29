package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.FallingTree;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.77: one animal on its own gnaws through the trunk of a small wild tree until it falls (FallingTree): the beaver, and a dinosaur with
 * its gene (ExtraGene.IRON_TEETH). The same trees as in DinoFellGoal: never one with something built near it or with a light beside it.
 */
public abstract class TreeGnawGoal extends Goal {
    /** Ticks between two trees in one neighbourhood. */
    protected static final int REST = 6000;
    private static final int WATCH = FallingTree.FALL + 10;
    protected final PathfinderMob mob;
    private final double pace;
    private DinoFellGoal.Tree tree;
    private int wait = 200, walk, time, bites, shown, fell;
    private long again;

    protected TreeGnawGoal(PathfinderMob mob, double pace) {
        this.mob = mob;
        this.pace = pace;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    /** Blocks from its middle to that of the trunk while it gnaws. */
    protected abstract double far();

    protected abstract boolean calm();

    /** Is this an hour at which it works? */
    protected abstract boolean hour();

    /** Every tick at the trunk; true when the teeth close. */
    protected abstract boolean bites(int time);

    /** Takes up or leaves the pose. */
    protected void pose(boolean on) {}

    /** How much of a block one bite takes, 1 = a beaver. */
    protected double strength() {
        return 1.0D;
    }

    /** The tree is down. */
    protected void done() {}

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public boolean canUse() {
        if (--wait > 0) return false;
        wait = 100;
        if (mob.isBaby() || !hour() || !calm() || !mob.onGround() || mob.level().getGameTime() < again || !mob.level().getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return false;
        tree = DinoFellGoal.look(mob, far());
        return tree != null;
    }

    @Override
    public void start() {
        walk = 500;
        time = 0;
        bites = 0;
        shown = -1;
        fell = 0;
    }

    @Override
    public boolean canContinueToUse() {
        if (fell > 0) return fell < WATCH && calm();
        return walk > 0 && calm() && mob.level().getBlockState(tree.foot()).is(BlockTags.LOGS);
    }

    @Override
    public void tick() {
        Vec3 trunk = Vec3.atBottomCenterOf(tree.foot());
        if (fell > 0) {
            fell++;
            double lean = Math.min(1.0D, fell / (double) FallingTree.FALL);
            mob.getLookControl().setLookAt(trunk.x + tree.way().getStepX() * tree.height() * lean, trunk.y + tree.height() * (1.0D - lean * lean), trunk.z + tree.way().getStepZ() * tree.height() * lean);
            return;
        }
        if (time == 0) {
            walk--;
            Vec3 to = DinoFellGoal.stand(tree.foot(), tree.way().getOpposite(), far());
            double off = to.subtract(mob.position()).horizontalDistanceSqr();
            if (off > 0.03D) {
                if (off < 2.5D || walk < 480 && off < 16.0D && mob.getNavigation().isDone()) {
                    mob.getNavigation().stop();
                    mob.getMoveControl().setWantedPosition(to.x, to.y, to.z, pace);
                } else if (walk % 20 == 19) mob.getNavigation().moveTo(to.x, to.y, to.z, pace);
                return;
            }
        }
        mob.getNavigation().stop();
        mob.setDeltaMovement(mob.getDeltaMovement().multiply(0.3D, 1.0D, 0.3D));
        float yaw = (float) (Mth.atan2(trunk.z - mob.getZ(), trunk.x - mob.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        mob.setYRot(Mth.approachDegrees(mob.getYRot(), yaw, 6.0F));
        mob.yBodyRot = mob.getYRot();
        mob.yHeadRot = mob.getYRot();
        mob.setXRot(0.0F);
        if (time == 0 && Math.abs(Mth.degreesDifference(mob.getYRot(), yaw)) > 4.0F) return;
        if (time++ == 0) pose(true);
        if (bites(time) && mob.level() instanceof ServerLevel server) bite(server);
    }

    private void bite(ServerLevel server) {
        bites++;
        BlockPos foot = tree.foot();
        BlockState wood = server.getBlockState(foot);
        double back = -0.52D;
        double high = Mth.clamp(mob.getEyeHeight(), 0.4D, 1.6D);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, wood), foot.getX() + 0.5D + tree.way().getStepX() * back, foot.getY() + high, foot.getZ() + 0.5D + tree.way().getStepZ() * back, bites % 4 == 0 ? 9 : 4, 0.12D, 0.10D, 0.12D, 0.05D);
        mob.playSound(bites % 4 == 0 ? SoundEvents.WOOD_BREAK : SoundEvents.WOOD_HIT, 0.5F, 0.9F + mob.getRandom().nextFloat() * 0.3F);
        double need = 20.0D * tree.height() / strength();
        show(server, Math.min(9, (int) (bites * 10 / need)));
        if (bites < need) return;
        show(server, -1);
        pose(false);
        DinoFellGoal.Tree now = DinoFellGoal.read(server, foot, tree.way()); // somebody may have built here meanwhile
        if (now == null || now.way() != tree.way()) {
            walk = 0;
            return;
        }
        FallingTree.fell(server, now.foot(), now.blocks(), now.way());
        fell = 1;
        again = server.getGameTime() + REST;
    }

    /** The cracks of a block that is being broken. */
    private void show(ServerLevel server, int stage) {
        if (stage == shown) return;
        shown = stage;
        server.destroyBlockProgress(-1 - Math.abs(tree.foot().hashCode() % 1000000), tree.foot(), stage);
    }

    /** Not again so soon: one of the family has just felled one. */
    public void rest() {
        again = Math.max(again, mob.level().getGameTime() + REST);
    }

    @Override
    public void stop() {
        if (mob.level() instanceof ServerLevel server) show(server, -1);
        pose(false);
        mob.getNavigation().stop();
        if (fell >= WATCH) done();
        wait = 400;
    }
}
