package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.DoublePlantBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/**
 * The plants on the horns (NewDinos.adorns, DinoAdornGoal, AdornLayer). Five places: the root and the bend of each horn and the forehead. They are
 * kept as one text, block ids with commas between them, which is also what the client gets. One falls off now and then and with every blow taken;
 * a flower or a sapling that lands on good ground takes root there.
 */
public class DinoTrims {
    public static final TagKey<Block> PLANTS = TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath("ingen_genes", "adornments"));
    public static final int PLACES = 5;
    /** Difference in plants that settles a dispute without a fight. */
    public static final int OUTDONE = 2;
    private static final int LASTS = 7000;

    private final BaseDinoEntity dino;
    private final Block[] worn = new Block[PLACES];
    private int left = LASTS;

    public DinoTrims(BaseDinoEntity dino) {
        this.dino = dino;
    }

    public int count() {
        int n = 0;
        for (Block b : worn) if (b != null) n++;
        return n;
    }

    /** What the horns are worth to rivals: up to half as strong again. */
    public double pomp() { return 1.0D + 0.1D * count(); }

    public static boolean fits(BlockState state) { return state.is(PLANTS); }

    /** The plant in this stack, or null. */
    @org.jetbrains.annotations.Nullable
    public static Block plant(ItemStack stack) {
        return stack.getItem() instanceof BlockItem item && item.getBlock().defaultBlockState().is(PLANTS) ? item.getBlock() : null;
    }

    public boolean hang(Block plant) {
        for (int i = 0; i < PLACES; i++) {
            if (worn[i] != null) continue;
            if (count() == 0) left = LASTS;
            worn[i] = plant;
            sync();
            return true;
        }
        return false;
    }

    public void tick() {
        if (count() == 0 || --left > 0) return;
        left = LASTS / 2 + dino.getRandom().nextInt(LASTS);
        lose();
    }

    /** One of them comes loose. */
    public void lose() {
        List<Integer> full = new ArrayList<>();
        for (int i = 0; i < PLACES; i++) if (worn[i] != null) full.add(i);
        if (full.isEmpty() || !(dino.level() instanceof ServerLevel server)) return;
        int i = full.get(dino.getRandom().nextInt(full.size()));
        Block b = worn[i];
        worn[i] = null;
        sync();
        Vec3 head = dino.position().add(Vec3.directionFromRotation(0.0F, dino.yBodyRot).scale(dino.getBbWidth() * 1.3D)).add(0.0D, dino.getBbHeight() * 0.7D, 0.0D);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, b.defaultBlockState()), head.x, head.y, head.z, 12, 0.3D, 0.3D, 0.3D, 0.05D);
        dino.playSound(SoundEvents.AZALEA_LEAVES_FALL, 1.0F, 0.9F);
        if (b instanceof BushBlock && server.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) root(server, BlockPos.containing(head), b.defaultBlockState());
    }

    private static void root(ServerLevel server, BlockPos from, BlockState plant) {
        for (int dy = 1; dy >= -3; dy--) {
            BlockPos at = from.above(dy);
            if (!server.getBlockState(at).isAir() || !plant.canSurvive(server, at)) continue;
            if (plant.getBlock() instanceof DoublePlantBlock) {
                if (server.getBlockState(at.above()).isAir()) DoublePlantBlock.placeAt(server, plant, at, Block.UPDATE_ALL);
            } else {
                server.setBlockAndUpdate(at, plant);
            }
            return;
        }
    }

    /** All of them, as items. */
    public List<ItemStack> shear() {
        List<ItemStack> out = new ArrayList<>();
        for (int i = 0; i < PLACES; i++) {
            if (worn[i] != null) out.add(new ItemStack(worn[i]));
            worn[i] = null;
        }
        sync();
        return out;
    }

    public String save() {
        StringBuilder s = new StringBuilder();
        if (count() == 0) return "";
        for (int i = 0; i < PLACES; i++) {
            if (i > 0) s.append(',');
            if (worn[i] != null) s.append(BuiltInRegistries.BLOCK.getKey(worn[i]));
        }
        return s.toString();
    }

    /** Used by the client too; a plant from a mod that is gone is left out. */
    public void load(String text) {
        String[] ids = text.split(",", -1);
        for (int i = 0; i < PLACES; i++) {
            ResourceLocation id = i < ids.length && !ids[i].isEmpty() ? ResourceLocation.tryParse(ids[i]) : null;
            Block b = id == null ? Blocks.AIR : BuiltInRegistries.BLOCK.get(id);
            worn[i] = b == Blocks.AIR ? null : b;
        }
    }

    @org.jetbrains.annotations.Nullable
    public Block worn(int place) { return worn[place]; }

    private void sync() { dino.showTrims(save()); }
}
