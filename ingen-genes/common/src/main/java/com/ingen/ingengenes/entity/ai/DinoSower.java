package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Ferns from the dung of a fern eater (NewDinos.ferns). The stomach of Borealopelta held almost only ferns, and charcoal: it fed where the forest
 * had burnt and ferns came up first (Brown et al. 2020). That it carried the spores along is a guess, after deer and slugs. Bare soil will do.
 */
public final class DinoSower {
    /** From the mouth to the other end. */
    private static final int THROUGH = 1200;
    /** No more once so many stand around it: one animal does not turn a forest into a fern bed. */
    private static final int ENOUGH = 24;

    private final BaseDinoEntity dino;
    private int meals;
    private int due;

    public DinoSower(BaseDinoEntity dino) {
        this.dino = dino;
    }

    public void ate() {
        if (meals++ == 0) due = dino.tickCount + THROUGH;
    }

    public void tick() {
        if (meals <= 0 || dino.tickCount < due || dino.isDinoSleeping() || dino.isInWater() || !(dino.level() instanceof ServerLevel server)) return;
        meals--;
        due = dino.tickCount + THROUGH / 4;
        if (!server.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return;
        BlockPos at = dino.blockPosition();
        int standing = 0;
        for (BlockPos p : BlockPos.betweenClosed(at.offset(-8, -2, -8), at.offset(8, 2, 8))) if (server.getBlockState(p).is(Blocks.FERN) || server.getBlockState(p).is(Blocks.LARGE_FERN)) standing++;
        BlockState fern = Blocks.FERN.defaultBlockState();
        for (int i = 0, sown = 0; i < 20 && sown < 2 && standing + sown < ENOUGH; i++) {
            BlockPos p = at.offset(dino.getRandom().nextInt(5) - 2, 1, dino.getRandom().nextInt(5) - 2);
            for (int dy = 0; dy < 3; dy++, p = p.below()) {
                if (!server.getBlockState(p).isAir() || !fern.canSurvive(server, p)) continue;
                server.setBlock(p, fern, Block.UPDATE_ALL);
                server.sendParticles(ParticleTypes.HAPPY_VILLAGER, p.getX() + 0.5D, p.getY() + 0.4D, p.getZ() + 0.5D, 4, 0.3D, 0.2D, 0.3D, 0.0D);
                sown++;
                break;
            }
        }
    }
}
