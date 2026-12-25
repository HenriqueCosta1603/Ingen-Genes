package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.NoteBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.DynamicGameEventListener;
import net.minecraft.world.level.gameevent.EntityPositionSource;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.level.gameevent.GameEventListener;
import net.minecraft.world.level.gameevent.PositionSource;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

/** The ears of a singing animal (NewDinos.sings): the notes it has heard on note blocks and when, and how long its choir has frightened hunters off. */
public class DinoTune implements GameEventListener {
    /** One note: 0 to 24, and the ticks since the first one. */
    public record Note(int note, int at) {
    }

    private static final int MOST = 24;
    /** How far a note block is heard; the game itself reports it no farther. */
    private static final int RADIUS = 16;

    private final PositionSource source;
    private final DynamicGameEventListener<DinoTune> ears = new DynamicGameEventListener<>(this);
    private final List<Note> notes = new ArrayList<>();
    private long first;
    private long last;
    @Nullable
    private Vec3 from;
    /** While it sings itself it does not listen. */
    boolean deaf;
    /** Game time until which hunters look for other prey. */
    long proudUntil;

    public DinoTune(BaseDinoEntity dino) {
        this.source = new EntityPositionSource(dino, dino.getEyeHeight());
    }

    public DynamicGameEventListener<DinoTune> ears() {
        return ears;
    }

    @Override
    public PositionSource getListenerSource() {
        return source;
    }

    @Override
    public int getListenerRadius() {
        return RADIUS;
    }

    @Override
    public boolean handleGameEvent(ServerLevel level, Holder<GameEvent> event, GameEvent.Context context, Vec3 pos) {
        if (deaf || !event.is(GameEvent.NOTE_BLOCK_PLAY.key())) return false;
        BlockState state = level.getBlockState(BlockPos.containing(pos));
        if (!(state.getBlock() instanceof NoteBlock)) return false;
        long now = level.getGameTime();
        if (notes.isEmpty() || now - last > DinoSingGoal.SILENCE * 4L) {
            notes.clear();
            first = now;
        }
        if (notes.size() < MOST) {
            notes.add(new Note(state.getValue(NoteBlock.NOTE), (int) (now - first)));
            last = now;
            from = pos;
        }
        return true;
    }

    public List<Note> notes() {
        return notes;
    }

    public long last() {
        return last;
    }

    @Nullable
    public Vec3 from() {
        return from;
    }

    public void forget() {
        notes.clear();
    }
}
