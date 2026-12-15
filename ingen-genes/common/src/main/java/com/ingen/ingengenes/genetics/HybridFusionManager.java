package com.ingen.ingengenes.genetics;

public final class HybridFusionManager {
    public static final int ABERRATION_THRESHOLD = 75;

    public record FusionResult(DnaGenome genome, int instabilityPercent, boolean isAberration) {}

    private HybridFusionManager() {}

    public static FusionResult fuse(DnaGenome primary, DnaGenome secondary, int donorCount, boolean forceMutation) {
        String a = primary.getSequence();
        String b = secondary.getSequence();
        StringBuilder fused = new StringBuilder(DnaGenome.TOTAL_LENGTH);

        // Interleave codons per locus (dominant codons from primary + secondary)
        for (int i = 0; i < DnaGenome.TOTAL_LENGTH; i += 3) {
            boolean pickA = ((i / 3) % 2 == 0);
            fused.append(pickA ? a.substring(i, i + 3) : b.substring(i, i + 3));
        }

        int instability = Math.min(100, 28 + donorCount * 10 + (forceMutation ? 45 : 0));
        return new FusionResult(new DnaGenome(fused.toString()), instability, instability >= ABERRATION_THRESHOLD);
    }
}
