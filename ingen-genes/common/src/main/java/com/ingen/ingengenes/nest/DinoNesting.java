package com.ingen.ingengenes.nest;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.genetics.DinoEggData;
import com.ingen.ingengenes.item.DinoEggItem;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.AABB;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

/** What a nesting animal (NewDinos.nests, NewDinos.broods) knows: the eggs it still carries, and where its nest is. */
public class DinoNesting {
    /** Without a place for a nest the eggs are laid on the ground after this time. */
    private static final int PATIENCE = 2400;
    /** Warms the ground around it (only for the nests of NewDinos.bakes). */
    public static final TagKey<Block> WARM_GROUND = TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "warm_ground"));

    private final BaseDinoEntity dino;
    public final List<DinoEggData> clutch = new ArrayList<>();
    @Nullable
    public BlockPos nest;
    private int carried;
    /** The adult that is bringing it food (for the young). */
    private int server = -1;
    private int servedUntil;

    public DinoNesting(BaseDinoEntity dino) {
        this.dino = dino;
    }

    public boolean servedBy(BaseDinoEntity adult) {
        return server == adult.getId() || dino.tickCount > servedUntil;
    }

    public void serve(BaseDinoEntity adult, int ticks) {
        server = adult.getId();
        servedUntil = dino.tickCount + ticks;
    }

    /** Once a tick on the server. */
    public void tick() {
        if (clutch.isEmpty()) carried = 0;
        else if (++carried > PATIENCE) drop();
    }

    /** Lays the eggs as items where it stands. */
    public void drop() {
        if (clutch.isEmpty()) return;
        for (DinoEggData egg : clutch) dino.spawnAtLocation(DinoEggItem.create(egg));
        dino.playSound(SoundEvents.SNIFFER_EGG_PLOP, 1.0F, 1.0F);
        clutch.clear();
    }

    @Nullable
    public DinoNestBlockEntity nestEntity() {
        return nest != null && dino.level().isLoaded(nest) && dino.level().getBlockEntity(nest) instanceof DinoNestBlockEntity be ? be : null;
    }

    public void save(CompoundTag tag) {
        if (!clutch.isEmpty()) tag.put("InGenClutch", DinoNestBlockEntity.write(clutch));
        if (nest != null) tag.putLong("InGenNest", nest.asLong());
    }

    public void load(CompoundTag tag) {
        DinoNestBlockEntity.read(tag.getList("InGenClutch", Tag.TAG_COMPOUND), clutch);
        nest = tag.contains("InGenNest") ? BlockPos.of(tag.getLong("InGenNest")) : null;
    }

    public static boolean hot(BlockState state) {
        return state.is(WARM_GROUND) && (!state.hasProperty(BlockStateProperties.LIT) || state.getValue(BlockStateProperties.LIT));
    }

    /** Something hot within three blocks to the side or in the ground below. */
    public static boolean heated(Level level, BlockPos nest) {
        for (BlockPos p : BlockPos.betweenClosed(nest.offset(-3, -3, -3), nest.offset(3, 1, 3))) {
            if (level.isLoaded(p) && hot(level.getBlockState(p))) return true;
        }
        return false;
    }

    /** The nests under plants in the loaded chunks around a spot. */
    public static List<DinoNestBlockEntity> around(Level level, BlockPos pos, int radius) {
        return around(level, pos, radius, false);
    }

    /** All nests of one kind in the loaded chunks around a spot; cheap, it only looks at the block entities. ring: those in which the parent sits. */
    public static List<DinoNestBlockEntity> around(Level level, BlockPos pos, int radius, boolean ring) {
        List<DinoNestBlockEntity> out = new ArrayList<>();
        for (int cx = SectionPos.blockToSectionCoord(pos.getX() - radius); cx <= SectionPos.blockToSectionCoord(pos.getX() + radius); cx++) {
            for (int cz = SectionPos.blockToSectionCoord(pos.getZ() - radius); cz <= SectionPos.blockToSectionCoord(pos.getZ() + radius); cz++) {
                LevelChunk chunk = level.getChunkSource().getChunkNow(cx, cz);
                if (chunk == null) continue;
                for (BlockEntity be : chunk.getBlockEntities().values()) {
                    if (be instanceof DinoNestBlockEntity nest && !nest.isRemoved() && nest.ring() == ring && nest.getBlockPos().closerThan(pos, radius)) out.add(nest);
                }
            }
        }
        out.sort((a, b) -> Double.compare(a.getBlockPos().distSqr(pos), b.getBlockPos().distSqr(pos)));
        return out;
    }

    /** Somebody took an egg or broke a nest: every adult of the colony goes for them. */
    public static void anger(Level level, BlockPos pos, Player player) {
        if (player.isCreative() || player.isSpectator()) return;
        boolean ring = level.getBlockEntity(pos) instanceof DinoNestBlockEntity nest && nest.ring();
        for (BaseDinoEntity adult : level.getEntitiesOfClass(BaseDinoEntity.class, new AABB(pos).inflate(20.0D, 8.0D, 20.0D),
                d -> d.isAlive() && d.growth() >= 0.8F && (ring ? NewDinos.broods(d.speciesId()) : NewDinos.nests(d.speciesId())))) {
            adult.setDinoSleeping(false);
            adult.setTarget(player);
            adult.callSound();
        }
    }
}
