package com.ingen.ingengenes.item;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.genetics.DinoEggData;
import com.ingen.ingengenes.genetics.DinoMutation;
import com.ingen.ingengenes.lab.LabSampling;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.UseOnContext;

import java.util.List;

/**
 * 2.0.20: egg made by the Cloning Tank. Works like a spawn egg, but the hatchling gets exactly the genome (and lab
 * mutation) written in the egg's {@link DinoEggData} component. The sex is 50/50 (no incubator temperature).
 */
public class ClonedEggItem extends Item {
    public ClonedEggItem(Properties properties) {
        super(properties);
    }

    public static ItemStack create(DinoEggData data) {
        ItemStack stack = new ItemStack(com.ingen.ingengenes.registry.GeneLabRegistries.CLONED_EGG.get());
        stack.set(com.ingen.ingengenes.registry.IncubationRegistries.EGG_DATA.get(), data);
        return stack;
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        ItemStack stack = context.getItemInHand();
        DinoEggData data = DinoEggItem.data(stack);
        if (data == null || !DinoSpecies.exists(data.species())) return InteractionResult.PASS;
        if (!(context.getLevel() instanceof ServerLevel level)) return InteractionResult.SUCCESS;
        BlockPos pos = context.getClickedPos().relative(context.getClickedFace());
        // 2.0.21: the cloned embryo can also die of genetic stress, or come out worse
        com.ingen.ingengenes.genetics.GeneticStress.Hatch roll =
                com.ingen.ingengenes.genetics.GeneticStress.hatchAndReport(level, pos, data);
        if (roll.dead()) {
            if (context.getPlayer() == null || !context.getPlayer().getAbilities().instabuild) stack.shrink(1);
            return InteractionResult.CONSUME;
        }
        data = roll.egg();
        EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.get(ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, data.species()));
        Entity entity = type.create(level);
        if (entity == null) return InteractionResult.FAIL;
        float yaw = context.getPlayer() != null ? context.getPlayer().getYRot() + 180.0F : 0.0F;
        entity.moveTo(pos.getX() + 0.5D, pos.getY(), pos.getZ() + 0.5D, yaw, 0.0F);
        if (entity instanceof BaseDinoEntity dino) {
            dino.finalizeSpawn(level, level.getCurrentDifficultyAt(pos), MobSpawnType.SPAWN_EGG, null);
            dino.hatchFrom(data, level.getRandom().nextBoolean());
        }
        level.addFreshEntity(entity);
        level.playSound(null, pos, SoundEvents.TURTLE_EGG_HATCH, SoundSource.NEUTRAL, 1.0F, 1.0F);
        level.sendParticles(ParticleTypes.HAPPY_VILLAGER, pos.getX() + 0.5D, pos.getY() + 0.5D, pos.getZ() + 0.5D, 10, 0.3D, 0.3D, 0.3D, 0.0D);
        if (context.getPlayer() == null || !context.getPlayer().getAbilities().instabuild) stack.shrink(1);
        return InteractionResult.CONSUME;
    }

    @Override
    public Component getName(ItemStack stack) {
        DinoEggData data = DinoEggItem.data(stack);
        if (data == null) return super.getName(stack);
        return Component.translatable("item.ingen_genes.cloned_egg.of", Component.translatable("entity.ingen_genes." + data.species()));
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("tooltip.ingen_genes.cloned_egg").withStyle(ChatFormatting.GRAY));
        DinoEggData data = DinoEggItem.data(stack);
        if (data == null) return;
        DinoMutation mutation = DinoMutation.byId(data.mutation());
        if (mutation != DinoMutation.NONE) {
            lines.add(Component.translatable("tooltip.ingen_genes.dino_egg.mutation", mutation.describe())
                    .withStyle(ChatFormatting.LIGHT_PURPLE));
        }
        // 2.0.21: genetic stress and what it means at hatching
        lines.add(com.ingen.ingengenes.genetics.GeneticStress.describe(data.stress(), false));
        if (data.stress() > 0) lines.add(com.ingen.ingengenes.genetics.GeneticStress.odds(data.stress()));
        if (data.mutations() > 0) {
            lines.add(Component.translatable("tooltip.ingen_genes.dino_egg.changed", data.mutations()).withStyle(ChatFormatting.DARK_PURPLE));
        }
        lines.add(Component.literal(String.join(" ", LabSampling.numericCodes(data.genomeOrDefault().getSequence())))
                .withStyle(ChatFormatting.AQUA));
    }
}
