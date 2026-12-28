package com.ingen.ingengenes;

import com.ingen.ingengenes.lab.FossilCatalog;
import com.ingen.ingengenes.registry.ModRegistries;
import dev.architectury.registry.ReloadListenerRegistry;
import net.minecraft.server.packs.PackType;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public final class InGenGenes {
    public static final String MOD_ID = "ingen_genes";
    public static final String MOD_VERSION = "2.0.73";
    public static final Logger LOGGER = LoggerFactory.getLogger("InGenGenes");

    private InGenGenes() {}

    public static void init() {
        LOGGER.info("Initializing InGen Genes v{} (Architectury Common)", MOD_VERSION);
        ModRegistries.registerAll();
        com.ingen.ingengenes.tablet.TabletNetwork.register(); // 2.0.73
        // 2.0.13: data-driven body parts per species (data/<ns>/fossil_parts/*.json)
        ReloadListenerRegistry.register(PackType.SERVER_DATA, new FossilCatalog.Loader(), FossilCatalog.Loader.ID);
    }
}
