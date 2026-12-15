package com.ingen.ingengenes.genetics;

import java.util.Map;

public final class AtavismEngine {
    public enum DonorSpecies {
        AXOLOTL(DnaGenome.GENE_REGENERATION, 28, "ATG-GCT-CGA"),
        CUTTLEFISH(DnaGenome.GENE_SKIN, 24, "CGT-TAC-GGA"),
        BAT(DnaGenome.GENE_NIGHT_VISION, 30, "TTC-AAG-CTG"),
        CHEETAH(DnaGenome.GENE_SPEED_RACE, 22, "GGA-CCT-ATC"),
        KOMODO(DnaGenome.GENE_AGGRESSION, 25, "CAG-TTG-ACC");

        public final int geneId;
        public final int boost;
        public final String codonSignature;

        DonorSpecies(int geneId, int boost, String codonSignature) {
            this.geneId = geneId;
            this.boost = boost;
            this.codonSignature = codonSignature;
        }
    }

    public static final Map<String, String> VANILLA_ATAVISM_TARGETS = Map.of(
            "minecraft:chicken", "atavistic_theropod_chicken",
            "minecraft:wolf", "atavistic_dire_wolf",
            "minecraft:pig", "atavistic_entelodont_boar",
            "minecraft:cow", "atavistic_aurochs",
            "minecraft:horse", "atavistic_hippidion"
    );

    private AtavismEngine() {}

    public static boolean supportsAtavism(String vanillaEntityId) {
        return VANILLA_ATAVISM_TARGETS.containsKey(vanillaEntityId);
    }
}
