package com.ingen.ingengenes.tablet;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.ai.DinoDustGoal;
import com.ingen.ingengenes.entity.ai.DinoSenses;
import com.ingen.ingengenes.entity.ai.DinoTemperament;
import com.ingen.ingengenes.toy.HangingLogBlock;
import com.ingen.ingengenes.toy.ScratchingLogBlock;
import com.ingen.ingengenes.toy.ToyBallEntity;
import com.ingen.ingengenes.track.MireBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

import java.util.EnumSet;
import java.util.Map;
import java.util.Set;
import java.util.WeakHashMap;

/**
 * 2.0.72: what a dinosaur finds around it, seen with the ranges and block lists its own goals use (DinoDrinkGoal,
 * DinoEatGoal, DinoPlayGoal and the goals of single species). One walk through the blocks per dinosaur, kept for three seconds.
 */
public final class DinoSurroundings {
    private static final int REACH = 16;
    private static final int WATER = 14;
    private static final int TOYS = 10;
    private static final long KEEP = 60L;
    private static final double PREY = 32.0D;

    /** Something in its surroundings that only some species use. */
    public enum Extra {
        FERNS, TREES, MEADOW, SHALLOWS, GRAVEL, MUD, LOOSE_GROUND, WARM_GROUND, LOGS, BERRIES, SUN;

        /** What this species looks for, besides food, water, company and toys. */
        public static Set<Extra> of(String id) {
            Set<Extra> set = EnumSet.noneOf(Extra.class);
            if (NewDinos.ferns(id)) set.add(FERNS);
            if (NewDinos.cranes(id) || NewDinos.prunes(id) || NewDinos.pulls(id) || NewDinos.browses(id) || NewDinos.perches(id)) set.add(TREES);
            if (NewDinos.mows(id)) set.add(MEADOW);
            if (NewDinos.angles(id) || NewDinos.stirs(id) || NewDinos.scoops(id) || NewDinos.dredges(id)) set.add(SHALLOWS);
            if (NewDinos.grinds(id)) set.add(GRAVEL);
            if (NewDinos.mires(id)) set.add(MUD);
            if (NewDinos.dusts(id)) set.add(LOOSE_GROUND);
            if (NewDinos.bakes(id)) set.add(WARM_GROUND);
            if (NewDinos.termites(id) > 0.0D || NewDinos.splinters(id) || NewDinos.sheds(id)) set.add(LOGS);
            if (NewDinos.orchards(id)) set.add(BERRIES);
            if (NewDinos.basks(id)) set.add(SUN);
            return set;
        }
    }

    private static final TagKey<Block> GROUND_COVER = tag("ground_cover");
    private static final TagKey<Block> TREETOP = tag("treetop_food");
    private static final TagKey<Block> WARM = tag("warm_ground");
    private static final Map<BaseDinoEntity, DinoSurroundings> SEEN = new WeakHashMap<>();

    private final long at;
    public boolean water;
    public boolean food;
    public boolean toys;
    public final Set<Extra> extras = EnumSet.noneOf(Extra.class);

    private DinoSurroundings(long at) {
        this.at = at;
    }

    private static TagKey<Block> tag(String path) {
        return TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath(com.ingen.ingengenes.InGenGenes.MOD_ID, path));
    }

    /** Server thread only. */
    public static DinoSurroundings of(BaseDinoEntity dino) {
        long now = dino.level().getGameTime();
        DinoSurroundings s = SEEN.get(dino);
        if (s == null || now - s.at >= KEEP || now < s.at) {
            s = new DinoSurroundings(now);
            s.look(dino);
            SEEN.put(dino, s);
        }
        return s;
    }

    private void look(BaseDinoEntity dino) {
        String id = dino.speciesId();
        DinoTemperament temp = dino.temperament();
        boolean plants = temp.eatsPlants();
        boolean crown = plants && (NewDinos.cranes(id) || NewDinos.prunes(id)) && dino.growth() >= 0.8F;
        boolean ferns = NewDinos.ferns(id);
        int head = (int) Math.ceil(dino.getEyeHeight());
        int above = Math.max(3, Math.min(head + 2, 14));
        BlockPos origin = dino.blockPosition();
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        water = dino.isInWater();
        for (int dx = -REACH; dx <= REACH; dx++) for (int dz = -REACH; dz <= REACH; dz++) {
            if (!dino.level().hasChunkAt(origin.getX() + dx, origin.getZ() + dz)) continue;
            int far = Math.max(Math.abs(dx), Math.abs(dz));
            for (int dy = -3; dy <= above; dy++) {
                BlockState s = dino.level().getBlockState(p.set(origin.getX() + dx, origin.getY() + dy, origin.getZ() + dz));
                if (s.isAir()) continue;
                if (dy <= 1 && s.getFluidState().is(FluidTags.WATER)) {
                    if (s.getFluidState().isSource() && dino.level().getBlockState(p.move(0, 1, 0)).isAir()) {
                        if (far <= WATER) water = true;
                        extras.add(Extra.SHALLOWS);
                    }
                    continue;
                }
                boolean leaves = s.is(BlockTags.LEAVES);
                boolean fern = s.is(Blocks.FERN) || s.is(Blocks.LARGE_FERN);
                if (leaves || s.is(TREETOP)) extras.add(Extra.TREES);
                if (fern) extras.add(Extra.FERNS);
                if (s.is(GROUND_COVER)) extras.add(Extra.MEADOW);
                if (s.is(BlockTags.LOGS)) extras.add(Extra.LOGS);
                if (dy <= 2) {
                    if (s.is(Blocks.GRAVEL)) extras.add(Extra.GRAVEL);
                    if (s.is(Blocks.MUD) || s.getBlock() instanceof MireBlock) extras.add(Extra.MUD);
                    if (DinoDustGoal.loose(s) != null) extras.add(Extra.LOOSE_GROUND);
                    if (s.is(WARM)) extras.add(Extra.WARM_GROUND);
                    if (s.is(Blocks.SWEET_BERRY_BUSH) || s.is(BlockTags.FLOWERS)) extras.add(Extra.BERRIES);
                }
                if (plants && !food) {
                    if (s.is(Blocks.HAY_BLOCK)) food = true;
                    else if (crown) food = s.is(TREETOP) || leaves;
                    else if (ferns) food = fern;
                    else food = dy <= 1 && (fern || s.is(Blocks.SHORT_GRASS) || s.is(Blocks.TALL_GRASS) || s.is(Blocks.SWEET_BERRY_BUSH) || NewDinos.mows(id) && s.is(GROUND_COVER))
                            || leaves && dy >= head - 2 && dy <= head + 1;
                }
                if (far <= TOYS && (s.getBlock() instanceof HangingLogBlock || dy <= 2 && s.getBlock() instanceof ScratchingLogBlock)) toys = true;
            }
        }
        if (dino.level().canSeeSky(BlockPos.containing(dino.getX(), dino.getEyeY(), dino.getZ()))) extras.add(Extra.SUN);
        if (!toys) toys = !dino.level().getEntitiesOfClass(ToyBallEntity.class, dino.getBoundingBox().inflate(16.0D, 4.0D, 16.0D)).isEmpty();
        if (!food) food = !dino.level().getEntitiesOfClass(ItemEntity.class, dino.getBoundingBox().inflate(12.0D, 4.0D, 12.0D), e -> dino.isFood(e.getItem())).isEmpty();
        if (!food && temp.hunts()) {
            food = DinoSenses.findCarcass(dino, 24.0D) != null
                    || !dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(PREY, 8.0D, PREY), e -> DinoSenses.isPrey(dino, e)).isEmpty();
        }
        if (!food) food = extras.contains(Extra.SHALLOWS) && (NewDinos.angles(id) || NewDinos.dredges(id)); // these find something in any pond
        extras.retainAll(Extra.of(id));
    }
}
