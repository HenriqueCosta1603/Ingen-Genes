package com.ingen.ingengenes.entity;

import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;

/** 2.0.77: client side: the nose of a living bird follows its path and the body leans into the curve (what BaseDinoEntity does for the pterosaurs). */
public final class FlightAttitude {
    private float pitch, pitchO, roll, rollO;

    void tick(LivingEntity e, int flight) {
        pitchO = pitch;
        rollO = roll;
        float p = 0.0F, r = 0.0F;
        if (flight != BaseDinoEntity.FLIGHT_NONE && flight != BaseDinoEntity.FLIGHT_TAKEOFF && flight != BaseDinoEntity.FLIGHT_LAND && flight != BaseDinoEntity.FLIGHT_HOVER && e.isAlive()) {
            double dx = e.getX() - e.xo, dy = e.getY() - e.yo, dz = e.getZ() - e.zo, flat = Math.sqrt(dx * dx + dz * dz);
            if (flat + Math.abs(dy) > 0.02D) p = Mth.clamp((float) Math.toDegrees(Math.atan2(dy, flat)), -70.0F, 35.0F) * (flight == BaseDinoEntity.FLIGHT_DIVE ? 1.0F : 0.7F);
            r = Mth.clamp(Mth.wrapDegrees(e.yBodyRot - e.yBodyRotO) * 8.0F, -50.0F, 50.0F);
        }
        pitch += (p - pitch) * 0.25F;
        roll += (r - roll) * 0.18F;
    }

    /** Under water: the nose follows the way, straight up and down as well. */
    void swim(LivingEntity e, boolean on) {
        pitchO = pitch;
        rollO = roll;
        float p = 0.0F, r = 0.0F;
        if (on && e.isAlive()) {
            double dx = e.getX() - e.xo, dy = e.getY() - e.yo, dz = e.getZ() - e.zo, flat = Math.sqrt(dx * dx + dz * dz);
            if (flat + Math.abs(dy) > 0.02D) p = Mth.clamp((float) Math.toDegrees(Math.atan2(dy, flat)), -75.0F, 75.0F);
            r = Mth.clamp(Mth.wrapDegrees(e.yBodyRot - e.yBodyRotO) * 3.0F, -30.0F, 30.0F);
        }
        pitch += (p - pitch) * 0.3F;
        roll += (r - roll) * 0.2F;
    }

    /** A jellyfish: the top of the bell goes first. */
    void drift(LivingEntity e, boolean on) {
        pitchO = pitch;
        rollO = roll;
        float p = 0.0F;
        if (on && e.isAlive()) {
            double dx = e.getX() - e.xo, dy = e.getY() - e.yo, dz = e.getZ() - e.zo, flat = Math.sqrt(dx * dx + dz * dz);
            p = flat + Math.abs(dy) > 0.008D ? Mth.clamp(-(float) Math.toDegrees(Math.atan2(flat, dy)), -105.0F, 0.0F) : pitch;
        }
        pitch += (p - pitch) * 0.07F;
    }

    public float pitch(float partial) { return Mth.lerp(partial, pitchO, pitch); }
    public float roll(float partial) { return Mth.lerp(partial, rollO, roll); }
}
