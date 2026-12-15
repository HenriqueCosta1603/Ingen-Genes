package com.ingen.ingengenes.toy;

import com.ingen.ingengenes.item.DescribedItem;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** 2.0.23: places a Toy Ball on the clicked block. */
public class ToyBallItem extends DescribedItem {
    public ToyBallItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        if (!level.isClientSide) {
            BlockPos pos = context.getClickedPos().relative(context.getClickedFace());
            ToyBallEntity ball = new ToyBallEntity(ToyRegistries.TOY_BALL_ENTITY.get(), level);
            Vec3 at = Vec3.atBottomCenterOf(pos);
            ball.moveTo(at.x, at.y, at.z, 0.0F, 0.0F);
            level.addFreshEntity(ball);
            level.playSound(null, pos, SoundEvents.SLIME_SQUISH_SMALL, SoundSource.NEUTRAL, 0.8F, 1.2F);
            if (context.getPlayer() == null || !context.getPlayer().getAbilities().instabuild) {
                context.getItemInHand().shrink(1);
            }
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
