package com.ingen.ingengenes.item;

import com.ingen.ingengenes.lab.AnimalDonor;
import com.ingen.ingengenes.lab.AnimalGeneData;
import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;

import java.util.List;

/**
 * Donor syringe. 2.0.12: right-click a living animal (cow, chicken, turtle, frog, axolotl...) to take a sample
 * (blood, feather, hair, skin). The syringe is used up; the sample goes to the DNA Extractor with an empty vial.
 */
public class DonorSyringeItem extends Item {
    public DonorSyringeItem(Properties properties) {
        super(properties);
    }

    /** 2.0.75: before the animal has its say: a horse or a llama nobody tamed shies away from any item, and a dolphin or a villager may want something else. */
    public static void registerEvents() {
        dev.architectury.event.events.common.InteractionEvent.INTERACT_ENTITY.register((player, entity, hand) -> {
            ItemStack stack = player.getItemInHand(hand);
            if (!(stack.getItem() instanceof DonorSyringeItem syringe) || player.isSpectator() || !(entity instanceof LivingEntity living) || !living.isAlive()) return dev.architectury.event.EventResult.pass();
            if (!(entity instanceof com.ingen.ingengenes.entity.GeneAnimalEntity) && AnimalDonor.byEntity(BuiltInRegistries.ENTITY_TYPE.getKey(entity.getType()).toString()) == null) return dev.architectury.event.EventResult.pass();
            return syringe.interactLivingEntity(stack, player, living, hand).consumesAction() ? dev.architectury.event.EventResult.interruptTrue() : dev.architectury.event.EventResult.pass();
        });
    }

    @Override
    public InteractionResult interactLivingEntity(ItemStack stack, Player player, LivingEntity target, InteractionHand hand) {
        String id = BuiltInRegistries.ENTITY_TYPE.getKey(target.getType()).toString();
        // 2.0.19: the InGen gene-donor animals give a Gene Fragment straight away (one clean locus)
        if (target instanceof com.ingen.ingengenes.entity.GeneAnimalEntity geneAnimal) {
            return takeFragment(stack, player, geneAnimal);
        }
        AnimalDonor donor = AnimalDonor.byEntity(id);
        if (donor == null) {
            if (!player.level().isClientSide) {
                player.displayClientMessage(Component.translatable("message.ingen_genes.syringe.no_donor").withStyle(ChatFormatting.GRAY), true);
            }
            return InteractionResult.PASS;
        }
        if (player.level() instanceof ServerLevel level) {
            int purity = 70 + level.getRandom().nextInt(26) - (target.isBaby() ? 10 : 0);
            ItemStack sample = new ItemStack(LabRegistries.ANIMAL_SAMPLE.get());
            sample.set(LabRegistries.ANIMAL_GENE_DATA.get(), new AnimalGeneData(donor.entityId, purity, ""));
            if (!player.getAbilities().instabuild) {
                stack.shrink(1);
            }
            if (!player.getInventory().add(sample)) {
                player.drop(sample, false);
            }
            level.playSound(null, target.blockPosition(), SoundEvents.BEEHIVE_SHEAR, SoundSource.PLAYERS, 0.6F, 1.4F);
            level.sendParticles(ParticleTypes.DAMAGE_INDICATOR, target.getX(), target.getY() + target.getBbHeight() * 0.6D,
                    target.getZ(), 2, 0.2D, 0.1D, 0.2D, 0.0D);
            player.displayClientMessage(Component.translatable("message.ingen_genes.syringe.taken",
                    Component.translatable("sample_kind.ingen_genes." + donor.sampleKind), Component.translatable(donor.nameKey()))
                    .withStyle(ChatFormatting.GREEN), true);
        }
        return InteractionResult.sidedSuccess(player.level().isClientSide);
    }

    private static InteractionResult takeFragment(ItemStack stack, Player player, com.ingen.ingengenes.entity.GeneAnimalEntity target) {
        com.ingen.ingengenes.lab.GeneAnimal animal = target.kind();
        if (player.level() instanceof ServerLevel level) {
            int purity = 75 + level.getRandom().nextInt(21) - (target.isBaby() ? 15 : 0);
            ItemStack fragment = new ItemStack(LabRegistries.GENE_FRAGMENT.get());
            fragment.set(LabRegistries.GENE_FRAGMENT_DATA.get(), com.ingen.ingengenes.lab.GeneFragmentData.of(animal, purity));
            if (!player.getAbilities().instabuild) {
                stack.shrink(1);
            }
            if (!player.getInventory().add(fragment)) {
                player.drop(fragment, false);
            }
            level.playSound(null, target.blockPosition(), SoundEvents.BEEHIVE_SHEAR, SoundSource.PLAYERS, 0.6F, 1.4F);
            level.sendParticles(ParticleTypes.DAMAGE_INDICATOR, target.getX(), target.getY() + target.getBbHeight() * 0.6D,
                    target.getZ(), 2, 0.2D, 0.1D, 0.2D, 0.0D);
            player.displayClientMessage(Component.translatable("message.ingen_genes.syringe.fragment",
                    Component.translatable("gene.ingen_genes." + animal.gene), Component.translatable(animal.nameKey()))
                    .withStyle(ChatFormatting.GREEN), true);
        }
        return InteractionResult.sidedSuccess(player.level().isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("tooltip.ingen_genes.donor_syringe").withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable("tooltip.ingen_genes.donor_syringe.step").withStyle(ChatFormatting.DARK_AQUA));
    }
}
