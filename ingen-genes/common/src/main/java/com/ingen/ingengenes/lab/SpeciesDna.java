package com.ingen.ingengenes.lab;

import java.util.Map;

/**
 * 2.0.11: where the DNA of the newer species comes from. Each one lives in the fossil region that matches its
 * real rock formation (see FossilRegion) and has a "signature" material that is three times as likely to
 * belong to it when cleaned or cut:
 * <ul>
 *   <li>Carnotaurus - desert (La Colonia Fm., Patagonia): skin impressions (SKIN_FEATHER)</li>
 *   <li>Parasaurolophus - badlands (Kirtland / Dinosaur Park Fm.): skin impressions (SKIN_FEATHER)</li>
 *   <li>Pachycephalosaurus - badlands (Hell Creek Fm.): skull dome (BONE)</li>
 *   <li>Compsognathus - forest (Solnhofen limestone, Late Jurassic): insect amber (AMBER_INSECT)</li>
 *   <li>Microraptor - swamp (Jehol Biota, Early Cretaceous): feather fossils (SKIN_FEATHER)</li>
 * </ul>
 */
public final class SpeciesDna {
    private static final Map<String, SourceType> SIGNATURE = Map.of(
            "carnotaurus", SourceType.SKIN_FEATHER,
            "parasaurolophus", SourceType.SKIN_FEATHER,
            "pachycephalosaurus", SourceType.BONE,
            "compsognathus", SourceType.AMBER_INSECT,
            "microraptor", SourceType.SKIN_FEATHER,
            // 2.0.19: the Oviraptor is famous for being found on its own nest; Baryonyx from its big claw (bone)
            "oviraptor", SourceType.EGG,
            "baryonyx", SourceType.BONE,
            "dimorphodon", SourceType.BONE);

    private SpeciesDna() {}

    public static SourceType signature(String species) {
        com.ingen.ingengenes.entity.NewDinos.NewDino d = com.ingen.ingengenes.entity.NewDinos.get(species);
        return d != null ? d.signature : SIGNATURE.get(species);
    }

    static int weight(String species, SourceType source) {
        return signature(species) == source ? 3 : 1;
    }
}
