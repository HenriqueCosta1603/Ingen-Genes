package com.ingen.ingengenes.tablet;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/**
 * 2.0.72: InGen field tablet. Used on a dinosaur, or aimed at one from up to {@link #AIM} blocks away, it shows how that
 * animal is doing and what it needs. Used on nothing, it lists the dinosaurs around the player, the worst off first.
 */
public class DinoTabletItem extends Item {
    /** Far enough to read a T. rex from outside its fence. */
    public static final double AIM = 32.0D;

    public DinoTabletItem(Properties properties) {
        super(properties);
    }

    /** Is one in either hand? */
    public static boolean heldBy(Player player) {
        return player.getMainHandItem().getItem() instanceof DinoTabletItem || player.getOffhandItem().getItem() instanceof DinoTabletItem;
    }

    @Override
    public InteractionResult interactLivingEntity(ItemStack stack, Player player, LivingEntity target, InteractionHand hand) {
        if (!(target instanceof BaseDinoEntity dino)) return InteractionResult.PASS;
        if (player instanceof ServerPlayer server) open(server, dino);
        return InteractionResult.sidedSuccess(player.level().isClientSide());
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        if (player instanceof ServerPlayer server) open(server, aimedAt(player));
        return InteractionResultHolder.sidedSuccess(player.getItemInHand(hand), level.isClientSide());
    }

    @Nullable
    private static BaseDinoEntity aimedAt(Player player) {
        Vec3 eye = player.getEyePosition();
        Vec3 look = player.getViewVector(1.0F).scale(AIM);
        HitResult wall = player.level().clip(new ClipContext(eye, eye.add(look), ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, player));
        Vec3 end = wall.getLocation();
        EntityHitResult hit = ProjectileUtil.getEntityHitResult(player.level(), player, eye, end,
                player.getBoundingBox().expandTowards(look).inflate(1.0D), e -> e instanceof BaseDinoEntity && e.isPickable(), 0.3F);
        if (hit != null && hit.getEntity() instanceof BaseDinoEntity dino) return dino;
        // the box of a large animal covers only its middle: also take its head, neck and tail
        BaseDinoEntity best = null;
        double nearest = Double.MAX_VALUE;
        for (BaseDinoEntity dino : player.level().getEntitiesOfClass(BaseDinoEntity.class, new AABB(eye, end).inflate(REACH), BaseDinoEntity::isPickable)) {
            double far = alongBody(dino, eye, end);
            if (far < nearest) {
                nearest = far;
                best = dino;
            }
        }
        return best;
    }

    /** Half of the longest animal, to find the ones whose head or tail is in the way. */
    private static final double REACH = 20.0D;

    /** Squared distance at which the line meets the animal between nose and tail, or MAX_VALUE. */
    private static double alongBody(BaseDinoEntity dino, Vec3 from, Vec3 to) {
        double size = dino.getAgeScale() * dino.getScale();
        double half = dino.species().lengthM() * size * 0.5D;
        double tall = Math.max(dino.getBbHeight(), dino.species().heightM() * size) + 0.3D;
        double wide = Math.max(0.4D, dino.getBbWidth() * 0.35D);
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.yBodyRot);
        double best = Double.MAX_VALUE;
        int steps = Mth.clamp(Mth.ceil(half / wide), 1, 16);
        for (int i = -steps; i <= steps; i++) {
            Vec3 at = dino.position().add(ahead.scale(half * i / steps));
            AABB part = new AABB(at.x - wide, at.y, at.z - wide, at.x + wide, at.y + tall, at.z + wide);
            double far = part.contains(from) ? 0.0D : part.clip(from, to).map(from::distanceToSqr).orElse(Double.MAX_VALUE);
            best = Math.min(best, far);
        }
        return best;
    }

    private static void open(ServerPlayer player, @Nullable BaseDinoEntity dino) {
        if (dino != null) TabletNetwork.sendStatus(player, dino, true);
        else TabletNetwork.sendNearby(player, true);
        player.playNotifySound(SoundEvents.NOTE_BLOCK_BIT.value(), SoundSource.PLAYERS, 0.35F, dino != null ? 1.6F : 1.2F);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("tooltip.ingen_genes.dino_tablet.dino").withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable("tooltip.ingen_genes.dino_tablet.air").withStyle(ChatFormatting.DARK_GRAY));
    }
}
