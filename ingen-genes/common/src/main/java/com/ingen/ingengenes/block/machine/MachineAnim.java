package com.ingen.ingengenes.block.machine;

import net.minecraft.util.Mth;

/** Client side clock of a machine: motors speed up and slow down instead of stopping dead, lids swing open. */
public final class MachineAnim {
    private float time;
    private float timeO;
    private float speed;
    private float speedO;
    private float open;
    private float openO;
    /** People looking inside (storage), from the block event. */
    public int viewers;

    public void tick(MachineEntity machine) {
        timeO = time;
        speedO = speed;
        openO = open;
        speed += ((machine.machineWorking() ? 1.0F : 0.0F) - speed) * 0.12F;
        if (speed < 0.004F) speed = 0.0F;
        time += speed / 20.0F;
        open = Mth.clamp(open + (viewers > 0 ? 0.07F : -0.07F), 0.0F, 1.0F);
    }

    /** Seconds of work so far. */
    public float time(float partialTick) {
        return Mth.lerp(partialTick, timeO, time);
    }

    /** 0 = stopped, 1 = running. */
    public float speed(float partialTick) {
        return Mth.lerp(partialTick, speedO, speed);
    }

    public float open(float partialTick) {
        return Mth.lerp(partialTick, openO, open);
    }
}
