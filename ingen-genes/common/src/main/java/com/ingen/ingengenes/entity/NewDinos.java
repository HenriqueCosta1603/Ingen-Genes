package com.ingen.ingengenes.entity;

import com.ingen.ingengenes.entity.DinoSpecies.Clade;
import com.ingen.ingengenes.entity.DinoSpecies.EggSize;
import com.ingen.ingengenes.entity.ai.DinoTemperament.Activity;
import com.ingen.ingengenes.entity.ai.DinoTemperament.Defense;
import com.ingen.ingengenes.entity.ai.DinoTemperament.Diet;
import com.ingen.ingengenes.entity.ai.DinoTemperament.Hunt;
import com.ingen.ingengenes.entity.ai.DinoTemperament.Social;
import com.ingen.ingengenes.lab.SourceType;
import org.jetbrains.annotations.Nullable;

import java.util.Collection;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * The 100 new dinosaurs (list: scripts/pipeline/new100/lista.json). One entry holds everything the code needs to know
 * about a species; registries, attributes, behaviour, renderers, spawn egg, guide and lab all read it from here.
 * Fossil regions and body parts are data: data/ingen_genes/fossil_parts/&lt;id&gt;.json.
 * Entries are written by scripts/pipeline/new100/novo.py from the module of the species, between the two markers.
 */
public final class NewDinos {
    private static final Map<String, NewDino> ALL = new LinkedHashMap<>();

    static {
        // <new dinos>
        dino("therizinosaurus", Clade.THEROPOD)
                .size(9.5, 4.8, 2.2, 0.95, 0.5)
                .body(5000, 4.2, 12)
                .egg(EggSize.MEDIUM, 12000, 0x4E3424, 0x2C7090)
                .life(Diet.HERBIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 35, 20, Defense.STAND)
                .strike(8, 26)
                .famousFor(SourceType.BONE)
                .browses()
                .warns()
                .render(0.95F, 1.7F);
        dino("giganotosaurus", Clade.THEROPOD)
                .size(12.6, 4.0, 2.4, 0.90, 0.8)
                .body(6800, 7.2, 26)
                .egg(EggSize.LARGE, 15000, 0x8A6A34, 0x2A2018)
                .life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 45, 25, Defense.FIGHT)
                .strike(7, 22)
                .famousFor(SourceType.BONE)
                .slashes()
                .render(1.0F, 1.6F);
        dino("styracosaurus", Clade.ORNITHISCHIAN)
                .size(5.3, 1.9, 1.7, 0.70, 0.5)
                .body(2400, 7.6, 13)
                .armor(4)
                .egg(EggSize.MEDIUM, 10000, 0x7A4A2A, 0x2E8FA6)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 40, Defense.STAND)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .warns()
                .charges()
                .render(0.8F, 1.1F);
        dino("amargasaurus", Clade.SAUROPOD)
                .size(10.0, 2.6, 1.9, 0.80, 0.7)
                .body(3000, 5.0, 12)
                .egg(EggSize.LARGE, 14000, 0x5C6A3C, 0xD8702C)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 25, Defense.STAND)
                .strike(8, 26)
                .famousFor(SourceType.BONE)
                .warns()
                .bristles()
                .render(1.0F, 1.6F);
        dino("utahraptor", Clade.THEROPOD)
                .size(6.0, 2.4, 1.3, 0.90, 1.0)
                .body(480, 7.0, 12)
                .egg(EggSize.MEDIUM, 9500, 0x4C3221, 0xCE963E)
                .life(Diet.CARNIVORE, Social.PACK, Hunt.AMBUSH, Activity.CATHEMERAL, 60, 45, Defense.FIGHT)
                .strike(7, 22)
                .famousFor(SourceType.BONE)
                .pounces()
                .render(0.76F, 0.9F);
        dino("kentrosaurus", Clade.ORNITHISCHIAN)
                .size(4.5, 1.9, 1.4, 0.55, 0.45)
                .body(1100, 5.5, 14)
                .armor(4)
                .egg(EggSize.MEDIUM, 9500, 0x8A4A26, 0xE8DCC0)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 25, Defense.STAND)
                .strike(7, 22)
                .famousFor(SourceType.BONE)
                .browses()
                .warns()
                .sweeps()
                .render(0.62F, 1.0F);
        dino("corythosaurus", Clade.ORNITHISCHIAN)
                .size(7.9, 3.0, 1.6, 0.85, 0.7)
                .body(3000, 9.5, 7)
                .egg(EggSize.LARGE, 11500, 0x3C485A, 0xD2622E)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 45, 40, Defense.FLEE)
                .strike(7, 26)
                .famousFor(SourceType.BONE)
                .booms()
                .render(0.8F, 1.3F);
        dino("ceratosaurus", Clade.THEROPOD)
                .size(6.0, 2.1, 1.3, 0.88, 0.5)
                .body(600, 8.0, 15)
                .egg(EggSize.MEDIUM, 10500, 0x2C3428, 0xE0B848)
                .life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.CATHEMERAL, 45, 30, Defense.FIGHT)
                .strike(6, 20)
                .famousFor(SourceType.TOOTH)
                .stashes()
                .render(0.76F, 0.95F);
        dino("mamenchisaurus", Clade.SAUROPOD)
                .size(21.0, 6.0, 3.0, 0.95, 1.0)
                .body(16000, 4.0, 18)
                .egg(EggSize.LARGE, 18000, 0x5A6A48, 0xC8B070)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 25, 15, Defense.STAND)
                .strike(10, 30)
                .famousFor(SourceType.BONE)
                .cranes(3.15, 4.32, 9.7)
                .render(1.2F, 2.4F);
        dino("protoceratops", Clade.ORNITHISCHIAN)
                .size(2.2, 0.9, 0.8, 0.70, 0.35)
                .body(83, 5.0, 5)
                .armor(2)
                .egg(EggSize.SMALL, 7000, 0xC8A070, 0x8A4428)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 45, 45, Defense.STAND)
                .strike(4, 20)
                .famousFor(SourceType.BONE)
                .warns()
                .clamps()
                .render(0.46F, 0.6F);
        dino("concavenator", Clade.THEROPOD)
                .size(5.9, 2.0, 1.2, 0.92, 0.45)
                .body(380, 9.0, 12)
                .egg(EggSize.MEDIUM, 9500, 0x5A5A38, 0xC84428)
                .life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.DIURNAL, 45, 30, Defense.FIGHT)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .basks()
                .render(0.76F, 0.85F);
        dino("euoplocephalus", Clade.ORNITHISCHIAN)
                .size(5.4, 1.65, 1.6, 0.50, 0.45)
                .body(2000, 5.5, 13)
                .armor(15)
                .egg(EggSize.MEDIUM, 10000, 0x55604A, 0xE0D2A8)
                .life(Diet.HERBIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 25, 15, Defense.STAND)
                .strike(8, 26)
                .famousFor(SourceType.BONE)
                .warns()
                .clubs()
                .render(0.76F, 1.3F);
        dino("ouranosaurus", Clade.ORNITHISCHIAN)
                .size(7.5, 2.9, 1.5, 0.57, 0.6)
                .body(2200, 7.0, 9)
                .egg(EggSize.LARGE, 11000, 0x7A5A3C, 0x3C8C8C)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 40, 35, Defense.FLEE)
                .strike(7, 24)
                .famousFor(SourceType.BONE)
                .looms()
                .render(0.8F, 1.3F);
        dino("suchomimus", Clade.THEROPOD)
                .size(10.3, 3.1, 1.7, 0.86, 0.6)
                .body(3000, 7.5, 16)
                .egg(EggSize.LARGE, 12500, 0x4A4C3A, 0xD0A440)
                .life(Diet.PISCIVORE, Social.SOLITARY, Hunt.FISHER, Activity.DIURNAL, 40, 20, Defense.FIGHT)
                .strike(6, 24)
                .famousFor(SourceType.TOOTH)
                .angles()
                .render(1.1F, 1.4F);
        dino("plateosaurus", Clade.SAUROPOD)
                .size(8.0, 2.4, 1.4, 0.80, 0.5)
                .body(1800, 6.0, 12)
                .egg(EggSize.MEDIUM, 11000, 0x7A3E22, 0xE8D6A8)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 40, 25, Defense.STAND)
                .strike(7, 24)
                .famousFor(SourceType.BONE)
                .pulls()
                .varies(0.70, 1.20)
                .render(0.88F, 1.2F);
        dino("deinocheirus", Clade.THEROPOD)
                .size(11.0, 4.3, 2.2, 0.78, 0.5)
                .body(6400, 4.4, 14)
                .egg(EggSize.LARGE, 14500, 0x3A4A3C, 0xD8C49A)
                .life(Diet.OMNIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 35, 25, Defense.STAND)
                .strike(8, 26)
                .famousFor(SourceType.BONE)
                .dredges()
                .warns()
                .render(0.95F, 1.8F);
        dino("pachyrhinosaurus", Clade.ORNITHISCHIAN)
                .size(7.0, 2.5, 2.1, 0.68, 0.45)
                .body(3500, 6.8, 14)
                .armor(5)
                .egg(EggSize.MEDIUM, 12000, 0x3A2C26, 0xD8C8A0)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 25, 35, Defense.STAND)
                .strike(7, 22)
                .famousFor(SourceType.BONE)
                .rings()
                .render(0.95F, 1.3F);
        dino("coelophysis", Clade.THEROPOD)
                .size(3.0, 0.95, 0.6, 0.90, 0.3)
                .body(20, 10.5, 4)
                .egg(EggSize.SMALL, 6500, 0x2E8C7C, 0xE8C24C)
                .life(Diet.CARNIVORE, Social.PACK, Hunt.PACK, Activity.DIURNAL, 70, 60, Defense.FLEE)
                .strike(4, 14)
                .famousFor(SourceType.BONE)
                .steals()
                .render(0.325F, 0.45F);
        dino("argentinosaurus", Clade.SAUROPOD)
                .size(33.0, 8.4, 4.4, 0.95, 1.0)
                .body(73000, 2.4, 40)
                .egg(EggSize.MEDIUM, 21000, 0xCBB48E, 0x8E6A48)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 15, 8, Defense.STAND)
                .strike(17, 40)
                .famousFor(SourceType.BONE)
                .cranes(4.68, 6.5, 11.96)
                .treads()
                .render(1.7F, 2.4F);
        dino("cryolophosaurus", Clade.THEROPOD)
                .size(6.5, 1.95, 1.2, 0.90, 0.5)
                .body(460, 9.0, 13)
                .egg(EggSize.MEDIUM, 10000, 0x4A5A68, 0xE8A83C)
                .life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.CATHEMERAL, 50, 35, Defense.FIGHT)
                .strike(6, 18)
                .famousFor(SourceType.TOOTH)
                .flaunts()
                .render(0.8F, 0.85F);
        dino("psittacosaurus", Clade.ORNITHISCHIAN)
                .size(2.0, 0.75, 0.55, 0.80, 0.25)
                .body(20, 9.0, 3)
                .egg(EggSize.SMALL, 6000, 0x6A4630, 0xE4CFA4)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 60, 60, Defense.FLEE)
                .strike(4, 14)
                .famousFor(SourceType.BONE)
                .hides()
                .render(0.4F, 0.4F);
        dino("yutyrannus", Clade.THEROPOD)
                .size(8.0, 2.4, 1.5, 0.98, 0.55)
                .body(1300, 8.6, 13)
                .egg(EggSize.LARGE, 12000, 0x2C2F37, 0xC8804A)
                .life(Diet.CARNIVORE, Social.PACK, Hunt.AMBUSH, Activity.DIURNAL, 45, 40, Defense.FIGHT)
                .strike(6, 18)
                .famousFor(SourceType.SKIN_FEATHER)
                .drives()
                .render(1.0F, 1.1F);
        dino("nigersaurus", Clade.SAUROPOD)
                .size(9.3, 2.3, 1.4, 0.80, 0.6)
                .body(2500, 6.2, 10)
                .egg(EggSize.MEDIUM, 12500, 0xB4663A, 0xEAD9B4)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 25, Defense.FLEE)
                .strike(10, 28)
                .famousFor(SourceType.TOOTH)
                .mows(3.7)
                .render(0.8F, 1.3F);
        dino("lambeosaurus", Clade.ORNITHISCHIAN)
                .size(7.0, 2.4, 1.5, 0.85, 0.7)
                .body(2900, 9.2, 7)
                .egg(EggSize.LARGE, 11500, 0x7A4630, 0xE6D2AE)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 55, 45, Defense.FLEE)
                .strike(7, 26)
                .famousFor(SourceType.BONE)
                .answers()
                .render(0.8F, 1.2F);
        dino("borealopelta", Clade.ORNITHISCHIAN)
                .size(5.5, 1.45, 1.4, 0.50, 0.45)
                .body(1300, 5.6, 8)
                .armor(14)
                .egg(EggSize.MEDIUM, 10500, 0x8C4A30, 0xE6D2B4)
                .life(Diet.HERBIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 25, 15, Defense.STAND)
                .strike(8, 26)
                .famousFor(SourceType.BONE)
                .hunkers()
                .ferns()
                .render(0.8F, 1.2F);
        dino("archaeopteryx", Clade.THEROPOD)
                .size(0.5, 0.26, 0.25, 0.85, 0.3)
                .body(0.9, 5.5, 1)
                .egg(EggSize.SMALL, 4500, 0x22201F, 0xC8B89A)
                .life(Diet.CARNIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 80, 45, Defense.FLEE)
                .strike(3, 12)
                .famousFor(SourceType.SKIN_FEATHER)
                .perches()
                .render(0.1235F, 0.1F);
        dino("carcharodontosaurus", Clade.THEROPOD)
                .size(12.2, 3.9, 2.4, 0.90, 0.8)
                .body(6200, 7.2, 26)
                .egg(EggSize.LARGE, 15000, 0xB07A3C, 0x241C18)
                .life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 45, 25, Defense.FIGHT)
                .strike(7, 22)
                .famousFor(SourceType.TOOTH)
                .slashes()
                .hoists()
                .render(1.0F, 1.6F);
        dino("kosmoceratops", Clade.ORNITHISCHIAN)
                .size(4.5, 1.6, 1.55, 0.70, 0.5)
                .body(1200, 7.0, 9)
                .armor(4)
                .egg(EggSize.MEDIUM, 9500, 0x7E3E22, 0x2F8C86)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 30, Defense.STAND)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .warns()
                .locks(2.24)
                .render(0.74F, 1.0F);
        dino("stenonychosaurus", Clade.THEROPOD)
                .size(2.5, 1.2, 0.57, 0.88, 0.45)
                .body(35, 11.5, 5)
                .egg(EggSize.SMALL, 7000, 0x4E6028, 0xE0D890)
                .life(Diet.OMNIVORE, Social.PACK, Hunt.PACK, Activity.NOCTURNAL, 75, 70, Defense.FIGHT)
                .strike(4, 14)
                .famousFor(SourceType.TOOTH)
                .outwits()
                .render(0.48F, 0.45F);
        dino("maiasaura", Clade.ORNITHISCHIAN)
                .size(8.2, 2.7, 1.6, 0.85, 0.5)
                .body(3200, 9.0, 8)
                .egg(EggSize.LARGE, 11000, 0x5A3426, 0xE8D8BC)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 55, 45, Defense.STAND)
                .strike(7, 26)
                .famousFor(SourceType.BONE)
                .nests()
                .render(0.8F, 1.3F);
        dino("acrocanthosaurus", Clade.THEROPOD)
                .size(11.5, 3.4, 2.3, 0.90, 0.8)
                .body(6000, 7.4, 26)
                .egg(EggSize.LARGE, 15000, 0x8E7F52, 0x2A2A1E)
                .life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 45, 25, Defense.FIGHT)
                .strike(7, 22)
                .famousFor(SourceType.FOOTPRINT)
                .hooks(2.9, 2.6)
                .render(1.0F, 1.5F);
        dino("gigantspinosaurus", Clade.ORNITHISCHIAN)
                .size(4.2, 1.75, 1.4, 0.50, 0.45)
                .body(700, 5.5, 13)
                .armor(5)
                .egg(EggSize.MEDIUM, 9000, 0x8A3A20, 0xECD6B4)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 22, Defense.STAND)
                .strike(7, 22)
                .famousFor(SourceType.BONE)
                .flanks()
                .render(0.585F, 1.1F);
        dino("edmontosaurus", Clade.ORNITHISCHIAN)
                .size(12.1, 3.7, 1.9, 0.95, 0.5)
                .body(5600, 8.6, 10)
                .egg(EggSize.LARGE, 12000, 0x4A4438, 0xDCD2BC)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 50, 40, Defense.FLEE)
                .strike(8, 26)
                .famousFor(SourceType.SKIN_FEATHER)
                .stampedes()
                .render(1.1F, 1.3F);
        dino("masiakasaurus", Clade.THEROPOD)
                .size(2.2, 0.85, 0.5, 0.88, 0.35)
                .body(20, 10.8, 4)
                .egg(EggSize.SMALL, 7000, 0x3A6E58, 0xE4DCC0)
                .life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 60, 60, Defense.FLEE)
                .strike(4, 14)
                .famousFor(SourceType.TOOTH)
                .plucks()
                .render(0.245F, 0.45F);
        dino("patagotitan", Clade.SAUROPOD)
                .size(28.0, 7.4, 3.6, 0.95, 1.0)
                .body(57000, 2.6, 38)
                .egg(EggSize.MEDIUM, 21000, 0xC9BFA6, 0x7A6450)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 14, 9, Defense.STAND)
                .strike(16, 38)
                .famousFor(SourceType.BONE)
                .cranes(4.5, 5.62, 10.53)
                .treads()
                .trails()
                .render(1.6F, 2.4F);
        dino("sinosauropteryx", Clade.THEROPOD)
                .size(1.0, 0.42, 0.34, 0.88, 0.2)
                .body(0.9, 9.6, 2)
                .egg(EggSize.SMALL, 6000, 0xE6D8BE, 0xB4683C)
                .life(Diet.CARNIVORE, Social.PAIR, Hunt.PURSUIT, Activity.DIURNAL, 60, 60, Defense.FLEE)
                .strike(4, 12)
                .famousFor(SourceType.SKIN_FEATHER)
                .jinks()
                .render(0.12F, 0.22F);
        dino("centrosaurus", Clade.ORNITHISCHIAN)
                .size(4.8, 1.8, 1.75, 0.70, 0.5)
                .body(2200, 7.4, 12)
                .armor(4)
                .egg(EggSize.MEDIUM, 10000, 0x5A3026, 0xE8D8BC)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 35, Defense.STAND)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .warns()
                .climbs()
                .render(0.8F, 1.05F);
        dino("albertosaurus", Clade.THEROPOD)
                .size(8.6, 2.6, 1.7, 0.95, 0.65)
                .body(2000, 9.2, 17)
                .egg(EggSize.LARGE, 12000, 0x7A3B22, 0xE4D0A8)
                .life(Diet.CARNIVORE, Social.PACK, Hunt.PURSUIT, Activity.DIURNAL, 45, 35, Defense.FIGHT)
                .strike(6, 18)
                .famousFor(SourceType.TOOTH)
                .relays()
                .render(0.8F, 1.5F);
        dino("miragaia", Clade.ORNITHISCHIAN)
                .size(6.5, 2.4, 1.7, 0.50, 0.45)
                .body(2000, 5.6, 14)
                .armor(4)
                .egg(EggSize.LARGE, 10000, 0x4E6A34, 0xD8D49A)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 24, Defense.STAND)
                .strike(7, 24)
                .famousFor(SourceType.BONE)
                .sweeps()
                .escorts()
                .render(0.8F, 1.2F);
        dino("struthiomimus", Clade.THEROPOD)
                .size(4.25, 1.9, 0.85, 0.92, 0.45)
                .body(150, 16.0, 6)
                .egg(EggSize.MEDIUM, 9000, 0xD9CDB2, 0x7C6A52)
                .life(Diet.OMNIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 55, 45, Defense.FLEE)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .feigns()
                .pulls(1.5, 2.2)
                .render(0.4F, 0.7F);
        dino("majungasaurus", Clade.THEROPOD)
                .size(6.4, 1.75, 1.35, 0.95, 0.65)
                .body(1100, 6.6, 14)
                .egg(EggSize.MEDIUM, 11000, 0x8A5A34, 0xE6D2A2)
                .life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.DIURNAL, 60, 35, Defense.FIGHT)
                .strike(6, 20)
                .famousFor(SourceType.TOOTH)
                .hooks(2.2, 2.1)
                .devours()
                .render(0.56F, 1.5F);
        dino("camarasaurus", Clade.SAUROPOD)
                .size(14.0, 5.6, 2.6, 0.93, 1.0)
                .body(14000, 4.6, 20)
                .egg(EggSize.MEDIUM, 17000, 0xB98A62, 0x4A3A34)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 22, Defense.STAND)
                .strike(16, 36)
                .famousFor(SourceType.TOOTH)
                .prunes(6.78, 4.12, 5.78, 1.24)
                .render(1.2F, 2.4F);
        dino("gastonia", Clade.ORNITHISCHIAN)
                .size(5.0, 1.35, 1.45, 0.46, 0.42)
                .body(1900, 5.2, 9)
                .armor(15)
                .egg(EggSize.MEDIUM, 10800, 0xB08E5A, 0x3E2E24)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 20, 18, Defense.STAND)
                .strike(9, 40)
                .famousFor(SourceType.BONE)
                .shears()
                .render(0.8F, 1.2F);
        dino("tsintaosaurus", Clade.ORNITHISCHIAN)
                .size(8.3, 2.7, 1.7, 0.85, 0.7)
                .body(2500, 9.0, 7)
                .egg(EggSize.LARGE, 11500, 0x3A3436, 0xC96A4A)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 55, 45, Defense.FLEE)
                .strike(7, 26)
                .famousFor(SourceType.TOOTH)
                .sings()
                .render(0.8F, 1.3F);
        dino("heterodontosaurus", Clade.ORNITHISCHIAN)
                .size(1.45, 0.6, 0.42, 0.88, 0.3)
                .body(6, 9.5, 3)
                .egg(EggSize.SMALL, 6500, 0x3A2C24, 0xE8DCC4)
                .life(Diet.OMNIVORE, Social.PAIR, Hunt.NONE, Activity.DIURNAL, 60, 60, Defense.FLEE)
                .strike(4, 14)
                .famousFor(SourceType.TOOTH)
                .varies(0.83, 1.20)
                .roots()
                .rattles()
                .render(0.183F, 0.35F);
        dino("austroraptor", Clade.THEROPOD)
                .size(6.1, 1.85, 1.0, 0.90, 0.9)
                .body(370, 10.0, 9)
                .egg(EggSize.MEDIUM, 9000, 0x5E6E7C, 0xE8E4D8)
                .life(Diet.PISCIVORE, Social.PAIR, Hunt.PURSUIT, Activity.CATHEMERAL, 45, 40, Defense.FIGHT)
                .strike(6, 18)
                .famousFor(SourceType.TOOTH)
                .stirs()
                .render(0.742F, 0.7F);
        dino("chasmosaurus", Clade.ORNITHISCHIAN)
                .size(4.6, 1.7, 1.75, 0.70, 0.5)
                .body(1700, 7.0, 10)
                .armor(3)
                .egg(EggSize.MEDIUM, 9800, 0x8A5A2E, 0xC8483A)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 32, Defense.STAND)
                .strike(5, 20)
                .famousFor(SourceType.BONE)
                .warns()
                .blushes()
                .render(0.8F, 1.0F);
        dino("daspletosaurus", Clade.THEROPOD)
                .size(8.9, 2.7, 1.9, 0.95, 0.95)
                .body(2800, 8.0, 21)
                .egg(EggSize.LARGE, 13000, 0x3A2A22, 0xD8CDB4)
                .life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 45, 30, Defense.FIGHT)
                .strike(7, 22)
                .famousFor(SourceType.TOOTH)
                .cradles()
                .scars()
                .render(0.8F, 1.6F);
        dino("shunosaurus", Clade.SAUROPOD)
                .size(9.5, 3.4, 2.0, 0.8, 0.8)
                .body(3000, 5.5, 18)
                .egg(EggSize.MEDIUM, 13000, 0x9A4A26, 0x2A2020)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 20, Defense.STAND)
                .strike(10, 26)
                .famousFor(SourceType.BONE)
                .sweeps()
                .duels()
                .grinds(3.9)
                .render(0.9F, 2.4F);
        dino("caudipteryx", Clade.THEROPOD)
                .size(1.0, 0.68, 0.42, 0.90, 0.4)
                .body(5, 9.0, 1)
                .egg(EggSize.SMALL, 5000, 0x23262B, 0xDAD2BE)
                .life(Diet.OMNIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 70, 60, Defense.FLEE)
                .strike(4, 12)
                .famousFor(SourceType.SKIN_FEATHER)
                .flaunts()
                .flushes()
                .grinds(0.32)
                .render(0.168F, 0.25F);
        dino("torvosaurus", Clade.THEROPOD)
                .size(10.0, 2.7, 2.0, 0.95, 0.95)
                .body(4000, 7.2, 24)
                .egg(EggSize.LARGE, 14000, 0x4A3826, 0xCDBB98)
                .life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.DIURNAL, 40, 30, Defense.FIGHT)
                .strike(7, 23)
                .famousFor(SourceType.EGG)
                .hooks(2.8, 2.5)
                .rips(3.3)
                .render(0.8F, 1.7F);
        dino("einiosaurus", Clade.ORNITHISCHIAN)
                .size(4.5, 1.6, 1.5, 0.70, 0.5)
                .body(1300, 7.8, 11)
                .armor(3)
                .egg(EggSize.MEDIUM, 9500, 0x7A4A32, 0xE6D6B4)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 28, 32, Defense.STAND)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .warns()
                .delves(1.8)
                .render(0.8F, 0.95F);
        dino("apatosaurus", Clade.SAUROPOD)
                .size(22.0, 5.4, 3.2, 0.93, 1.0)
                .body(21000, 4.2, 26)
                .egg(EggSize.LARGE, 18500, 0x5F6E7C, 0xE8E2D4)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 25, 16, Defense.STAND)
                .strike(16, 40)
                .famousFor(SourceType.BONE)
                .smashes()
                .render(1.3F, 3.2F);
        dino("irritator", Clade.THEROPOD)
                .size(7.0, 2.1, 1.2, 0.88, 0.7)
                .body(1000, 7.8, 11)
                .egg(EggSize.MEDIUM, 10500, 0x2E5A48, 0xC87840)
                .life(Diet.PISCIVORE, Social.SOLITARY, Hunt.FISHER, Activity.DIURNAL, 40, 26, Defense.FIGHT)
                .strike(4, 15)
                .famousFor(SourceType.TOOTH)
                .scoops(3.0)
                .render(0.75F, 1.0F);
        dino("olorotitan", Clade.ORNITHISCHIAN)
                .size(8.0, 3.2, 1.7, 0.85, 0.7)
                .body(3000, 9.4, 7)
                .egg(EggSize.LARGE, 11500, 0xD8D6D0, 0xB23A2E)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 55, 45, Defense.FLEE)
                .strike(7, 26)
                .famousFor(SourceType.BONE)
                .pairs(3.85)
                .render(0.8F, 1.3F);
        dino("sauropelta", Clade.ORNITHISCHIAN)
                .size(5.5, 1.35, 1.45, 0.50, 0.42)
                .body(1700, 5.4, 9)
                .armor(14)
                .egg(EggSize.MEDIUM, 10800, 0x8E5B3C, 0xE8D6AE)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 25, 18, Defense.STAND)
                .strike(9, 30)
                .famousFor(SourceType.BONE)
                .dusts()
                .noses(4.9)
                .render(0.8F, 1.2F);
        dino("mononykus", Clade.THEROPOD)
                .size(1.1, 0.58, 0.36, 0.90, 0.2)
                .body(3.5, 11.0, 1)
                .egg(EggSize.SMALL, 6000, 0xD8C6A2, 0x8A5A36)
                .life(Diet.OMNIVORE, Social.PAIR, Hunt.NONE, Activity.NOCTURNAL, 65, 45, Defense.FLEE)
                .strike(4, 12)
                .famousFor(SourceType.BONE)
                .termites(0.78)
                .render(0.12F, 0.22F);
        dino("megalosaurus", Clade.THEROPOD)
                .size(7.0, 1.9, 1.35, 0.95, 0.65)
                .body(1000, 8.1, 14)
                .egg(EggSize.MEDIUM, 11000, 0x5A4E42, 0xD8CDB6)
                .life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.DIURNAL, 45, 30, Defense.FIGHT)
                .strike(7, 21)
                .famousFor(SourceType.BONE)
                .tracks()
                .noses(5.2)
                .render(0.6F, 1.2F);
        dino("huayangosaurus", Clade.ORNITHISCHIAN)
                .size(4.6, 1.6, 1.3, 0.50, 0.45)
                .body(600, 5.8, 13)
                .armor(4)
                .egg(EggSize.MEDIUM, 9000, 0x7A2A1E, 0xE0B040)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 22, Defense.STAND)
                .strike(7, 20)
                .famousFor(SourceType.BONE)
                .sweeps()
                .grooms(3.22, 0.64)
                .noses(4.4)
                .render(0.6F, 1.1F);
        dino("tarbosaurus", Clade.THEROPOD)
                .size(9.9, 2.9, 2.0, 0.95, 0.65)
                .body(4200, 8.2, 24)
                .egg(EggSize.LARGE, 14000, 0x5A4632, 0xE2CFA4)
                .life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 45, 30, Defense.FIGHT)
                .strike(7, 22)
                .famousFor(SourceType.TOOTH)
                .tugs(3.65)
                .noses(7.4)
                .render(0.9F, 1.8F);
        dino("dryosaurus", Clade.ORNITHISCHIAN)
                .size(3.0, 1.15, 0.62, 0.90, 0.35)
                .body(100, 13.5, 5)
                .egg(EggSize.SMALL, 7500, 0x8A5230, 0xF2EAD6)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 60, 60, Defense.FLEE)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .flags()
                .noses(3.15)
                .render(0.3F, 0.55F);
        dino("saltasaurus", Clade.SAUROPOD)
                .size(8.5, 2.4, 1.9, 0.90, 1.0)
                .body(2500, 5.0, 21)
                .egg(EggSize.SMALL, 15000, 0xD8CDB6, 0x9A8468)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 40, 30, Defense.STAND)
                .strike(9, 30)
                .famousFor(SourceType.EGG)
                .nests()
                .bakes()
                .prunes(3.04, 4.76, 4.39, 1.1)
                .rears()
                .noses(9.2)
                .render(0.75F, 1.7F);
        dino("monolophosaurus", Clade.THEROPOD)
                .size(5.2, 1.6, 1.05, 0.95, 0.65)
                .body(475, 8.6, 14)
                .egg(EggSize.MEDIUM, 9000, 0x9A7A5E, 0xE4D2B4)
                .life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.DIURNAL, 40, 30, Defense.FIGHT)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .mires()
                .noses(4.6)
                .render(0.49F, 0.95F);
        dino("nasutoceratops", Clade.ORNITHISCHIAN)
                .size(4.5, 1.6, 1.6, 0.70, 0.5)
                .body(1500, 7.4, 12)
                .armor(3)
                .egg(EggSize.MEDIUM, 9500, 0x4A3024, 0xE0A03C)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 32, Defense.STAND)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .warns()
                .locks(1.98)
                .adorns(1.9)
                .render(0.8F, 0.95F);
        dino("herrerasaurus", Clade.THEROPOD)
                .size(4.8, 1.35, 0.95, 0.85, 0.65)
                .body(210, 8.8, 12)
                .egg(EggSize.MEDIUM, 8400, 0xA06A4C, 0xE2CBAA)
                .life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.CATHEMERAL, 36, 28, Defense.FIGHT)
                .strike(6, 18)
                .famousFor(SourceType.BONE)
                .snatches()
                .scars()
                .noses(4.6)
                .render(0.4476F, 0.8F);
        dino("gigantoraptor", Clade.THEROPOD)
                .size(7.5, 2.55, 1.7, 0.92, 0.42)
                .body(1800, 12.0, 14)
                .egg(EggSize.LARGE, 12000, 0x86A39A, 0x4A625E)
                .life(Diet.OMNIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 40, 30, Defense.STAND)
                .strike(6, 22)
                .famousFor(SourceType.EGG)
                .broods()
                .warns()
                .render(0.8F, 1.2F);
        dino("saurolophus", Clade.ORNITHISCHIAN)
                .size(9.8, 3.4, 1.9, 0.88, 0.6)
                .body(3000, 9.2, 8)
                .egg(EggSize.LARGE, 11500, 0xB9A98A, 0x5C4A36)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 58, 50, Defense.FLEE)
                .strike(7, 28)
                .famousFor(SourceType.BONE)
                .balloons(9.8)
                .noses(9.6)
                .render(0.8F, 1.5F);
        dino("minmi", Clade.ORNITHISCHIAN)
                .size(3.0, .80, .95, 0.72, 0.36)
                .body(300, 8.4, 4)
                .armor(10)
                .egg(EggSize.SMALL, 8400, 0x23262A, 0x3E8FC0)
                .life(Diet.HERBIVORE, Social.PAIR, Hunt.NONE, Activity.DIURNAL, 30, 20, Defense.FLEE)
                .strike(6, 24)
                .famousFor(SourceType.BONE)
                .orchards()
                .noses(2.7)
                .render(0.5F, 0.75F);
        dino("guanlong", Clade.THEROPOD)
                .size(3.5, 1.05, 0.75, 0.82, 0.50)
                .body(125, 9.4, 7)
                .egg(EggSize.SMALL, 7800, 0xD8C49C, 0x4A5E8C)
                .life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 24, 26, Defense.FLEE)
                .strike(6, 16)
                .famousFor(SourceType.BONE)
                .woos()
                .noses(3.1)
                .render(0.327F, 0.55F);
        dino("europasaurus", Clade.SAUROPOD)
                .size(6.2, 1.75, 1.2, 0.82, 1.0)
                .body(1500, 6.5, 24)
                .egg(EggSize.SMALL, 13000, 0xC9BE9C, 0x5E6B45)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 25, 24, Defense.STAND)
                .strike(7, 30)
                .famousFor(SourceType.TOOTH)
                .noses(7.3)
                .crosses()
                .render(0.7F, 2.4F);
        dino("zuniceratops", Clade.ORNITHISCHIAN)
                .size(3.3, 1.2, 0.95, 0.70, 0.5)
                .body(170, 9.0, 12)
                .armor(1)
                .egg(EggSize.SMALL, 7500, 0x5A4030, 0xB8C48C)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 32, Defense.STAND)
                .strike(6, 20)
                .famousFor(SourceType.TOOTH)
                .warns()
                .noses(4.3)
                .locks(1.45)
                .fells(1.72)
                .render(0.6F, 0.95F);
        dino("ornithomimus", Clade.THEROPOD)
                .size(3.8, 1.8, 0.80, 0.92, 0.45)
                .body(165, 17.0, 6)
                .egg(EggSize.MEDIUM, 9000, 0xCFD6C4, 0x6C7A66)
                .life(Diet.OMNIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 60, 50, Defense.FLEE)
                .strike(6, 20)
                .famousFor(SourceType.SKIN_FEATHER)
                .noses(4.4)
                .races()
                .render(0.4F, 0.7F);
        dino("rugops", Clade.THEROPOD)
                .size(5.0, 1.55, 1.0, 0.95, 0.6)
                .body(345, 9.2, 12)
                .egg(EggSize.MEDIUM, 9000, 0xC08A54, 0x6E4A34)
                .life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.DIURNAL, 35, 28, Defense.FLEE)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .leads()
                .noses(4.4)
                .render(0.45F, 0.95F);
        dino("tuojiangosaurus", Clade.ORNITHISCHIAN)
                .size(6.9, 2.6, 2.1, 0.60, 0.5)
                .body(2800, 5.2, 13)
                .armor(5)
                .egg(EggSize.LARGE, 12000, 0x4A3A30, 0xD88A3A)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 34, 26, Defense.STAND)
                .strike(10, 26)
                .famousFor(SourceType.BONE)
                .sweeps()
                .splinters(2.1, 3.0)
                .noses(6.3)
                .render(0.8F, 1.1F);
        dino("homalocephale", Clade.ORNITHISCHIAN)
                .size(1.8, 0.65, 0.45, 0.85, 0.35)
                .body(45, 11.0, 4)
                .egg(EggSize.SMALL, 6500, 0xC9A878, 0x5A4636)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 60, 45, Defense.STAND)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .locks(0.55)
                .shoves(0.56)
                .noses(1.75)
                .render(0.2F, 0.45F);
        dino("muttaburrasaurus", Clade.ORNITHISCHIAN)
                .size(8.0, 3.3, 1.9, 0.92, 0.55)
                .body(2800, 8.6, 9)
                .egg(EggSize.LARGE, 11000, 0xC8B48C, 0x6B4A32)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 60, 45, Defense.FLEE)
                .strike(7, 26)
                .famousFor(SourceType.BONE)
                .scents(3.5)
                .noses(7.6)
                .render(0.8F, 1.35F);
        dino("dromaeosaurus", Clade.THEROPOD)
                .size(2.0, 0.95, 0.55, 0.85, 0.40)
                .body(16, 10.8, 6)
                .egg(EggSize.SMALL, 6800, 0x33241E, 0xD8622C)
                .life(Diet.CARNIVORE, Social.PACK, Hunt.PACK, Activity.CATHEMERAL, 60, 45, Defense.FIGHT)
                .strike(5, 16)
                .famousFor(SourceType.TOOTH)
                .cracks(0.57)
                .render(0.36F, 0.45F);
        dino("dreadnoughtus", Clade.SAUROPOD)
                .size(22.5, 5.6, 3.5, 0.95, 1.0)
                .body(40000, 2.8, 36)
                .egg(EggSize.MEDIUM, 20000, 0x3C4048, 0xD8D2C2)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 14, 9, Defense.STAND)
                .strike(16, 38)
                .famousFor(SourceType.BONE)
                .cranes(3.82, 4.45, 8.96)
                .treads()
                .bulwarks()
                .render(1.3F, 2.4F);
        dino("eoraptor", Clade.SAUROPOD)
                .size(1.3, 0.55, 0.4, 0.9, 0.3)
                .body(6, 10.5, 2)
                .egg(EggSize.SMALL, 6000, 0x6E5A48, 0xE6DCC8)
                .life(Diet.OMNIVORE, Social.PACK, Hunt.NONE, Activity.DIURNAL, 60, 60, Defense.FLEE)
                .strike(4, 12)
                .famousFor(SourceType.BONE)
                .varies(0.85, 1.15)
                .unearths(0.24)
                .render(0.192F, 0.2F);
        dino("diabloceratops", Clade.ORNITHISCHIAN)
                .size(4.5, 1.7, 1.6, 0.70, 0.5)
                .body(1300, 7.2, 12)
                .armor(4)
                .egg(EggSize.MEDIUM, 9500, 0x6A2018, 0xE8C8A0)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 32, Defense.STAND)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .warns()
                .parries()
                .render(0.8F, 0.95F);
        dino("mapusaurus", Clade.THEROPOD)
                .size(11.0, 3.4, 2.2, 0.90, 0.75)
                .body(4800, 7.6, 23)
                .egg(EggSize.LARGE, 14500, 0xB0685E, 0x3A1C22)
                .life(Diet.CARNIVORE, Social.PACK, Hunt.AMBUSH, Activity.DIURNAL, 45, 28, Defense.FIGHT)
                .strike(7, 20)
                .famousFor(SourceType.BONE)
                .slashes()
                .carves()
                .render(1.0F, 1.45F);
        dino("anzu", Clade.THEROPOD)
                .size(3.5, 1.9, 0.95, 0.90, 0.36)
                .body(250, 14.0, 9)
                .egg(EggSize.MEDIUM, 9000, 0x2E5A54, 0xC9A65A)
                .life(Diet.OMNIVORE, Social.PAIR, Hunt.NONE, Activity.DIURNAL, 34, 26, Defense.STAND)
                .strike(6, 18)
                .famousFor(SourceType.BONE)
                .stamps()
                .warns()
                .render(0.44F, 1.2F);
        dino("polacanthus", Clade.ORNITHISCHIAN)
                .size(5.0, 1.35, 1.45, 0.48, 0.42)
                .body(1800, 5.4, 9)
                .armor(14)
                .egg(EggSize.MEDIUM, 10800, 0x6E7A5C, 0xD8CDB0)
                .life(Diet.HERBIVORE, Social.PAIR, Hunt.NONE, Activity.DIURNAL, 22, 16, Defense.STAND)
                .strike(12, 34)
                .famousFor(SourceType.BONE)
                .plugs()
                .render(0.8F, 1.2F);
        dino("gryposaurus", Clade.ORNITHISCHIAN)
                .size(8.4, 3.0, 1.75, 0.85, 0.6)
                .body(3000, 9.0, 8)
                .egg(EggSize.LARGE, 11500, 0xA8957A, 0x4E5A48)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 55, 48, Defense.FLEE)
                .strike(7, 26)
                .famousFor(SourceType.BONE)
                .boosts()
                .render(0.8F, 1.35F);
        dino("dicraeosaurus", Clade.SAUROPOD)
                .size(14.0, 3.0, 2.2, 0.85, 0.75)
                .body(5500, 5.0, 16)
                .egg(EggSize.LARGE, 15000, 0x4A4C50, 0xB06A3C)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 35, 25, Defense.STAND)
                .strike(10, 30)
                .famousFor(SourceType.BONE)
                .warns()
                .lights(4.45, 5.4, 2.6)
                .render(1.1F, 2.0F);
        dino("leaellynasaura", Clade.ORNITHISCHIAN)
                .size(1.95, 0.62, 0.40, 0.90, 0.35)
                .body(9, 11.5, 4)
                .egg(EggSize.SMALL, 6000, 0xB9C2C4, 0x4C5660)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 45, 55, Defense.FLEE)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .coils(0.40)
                .noses(2.1)
                .render(0.16F, 0.4F);
        dino("rajasaurus", Clade.THEROPOD)
                .size(6.6, 2.0, 1.35, 0.95, 0.65)
                .body(1250, 7.4, 14)
                .egg(EggSize.MEDIUM, 11000, 0xC8742E, 0x2A201C)
                .life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.DIURNAL, 65, 45, Defense.FIGHT)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .reigns()
                .render(0.576F, 1.5F);
        dino("bajadasaurus", Clade.SAUROPOD)
                .size(10.0, 2.6, 1.9, 0.80, 0.7)
                .body(3200, 5.0, 12)
                .egg(EggSize.LARGE, 14000, 0x4E3020, 0xE2CFA4)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 25, Defense.STAND)
                .strike(8, 26)
                .famousFor(SourceType.BONE)
                .warns()
                .attracts()
                .render(1.0F, 1.6F);
        dino("sinornithosaurus", Clade.THEROPOD)
                .size(1.2, 0.52, 0.34, 0.88, 0.26)
                .body(4, 10.6, 3)
                .egg(EggSize.SMALL, 6000, 0x3C5A58, 0xC9D2C2)
                .life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.CATHEMERAL, 60, 55, Defense.FLEE)
                .strike(4, 14)
                .famousFor(SourceType.SKIN_FEATHER)
                .envenoms()
                .render(0.224F, 0.3F);
        dino("qianzhousaurus", Clade.THEROPOD)
                .size(6.5, 1.95, 1.2, 0.95, 0.65)
                .body(757, 8.6, 13)
                .egg(EggSize.MEDIUM, 11000, 0x5A3A22, 0xE2B64A)
                .life(Diet.CARNIVORE, Social.PAIR, Hunt.PURSUIT, Activity.CATHEMERAL, 40, 40, Defense.FIGHT)
                .strike(6, 18)
                .famousFor(SourceType.TOOTH)
                .tweezes()
                .render(0.64F, 1.5F);
        dino("regaliceratops", Clade.ORNITHISCHIAN)
                .size(5.0, 1.9, 1.8, 0.70, 0.5)
                .body(2000, 7.0, 12)
                .armor(5)
                .egg(EggSize.MEDIUM, 10000, 0x8A2F1C, 0xF0C24A)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 25, 38, Defense.STAND)
                .strike(6, 20)
                .famousFor(SourceType.BONE)
                .warns()
                .jousts()
                .render(0.8F, 0.95F);
        dino("wuerhosaurus", Clade.ORNITHISCHIAN)
                .size(7.0, 2.6, 2.2, 0.62, 0.5)
                .body(4000, 5.0, 13)
                .armor(5)
                .egg(EggSize.LARGE, 13000, 0xC8A878, 0xA8482C)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 34, 26, Defense.STAND)
                .strike(10, 26)
                .famousFor(SourceType.BONE)
                .sweeps()
                .dews()
                .render(0.8F, 1.1F);
        dino("beipiaosaurus", Clade.THEROPOD)
                .size(2.2, 1.15, 0.62, 0.90, 0.30)
                .body(40, 7.0, 5)
                .egg(EggSize.SMALL, 7000, 0x5A3E28, 0xD8C49A)
                .life(Diet.HERBIVORE, Social.PAIR, Hunt.NONE, Activity.DIURNAL, 40, 34, Defense.STAND)
                .strike(8, 22)
                .famousFor(SourceType.SKIN_FEATHER)
                .composts()
                .warns()
                .render(0.32F, 0.6F);
        dino("shantungosaurus", Clade.ORNITHISCHIAN)
                .size(15.0, 4.6, 2.5, 0.88, 0.55)
                .body(13000, 7.2, 16)
                .egg(EggSize.LARGE, 14000, 0x5A3828, 0xE4D8C0)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 34, 30, Defense.STAND)
                .strike(8, 30)
                .famousFor(SourceType.BONE)
                .mills()
                .answers()
                .render(1.3F, 1.3F);
        dino("massospondylus", Clade.SAUROPOD)
                .size(5.0, 1.7, 0.9, 0.82, 0.45)
                .body(170, 7.6, 6)
                .egg(EggSize.MEDIUM, 9000, 0x5E7A3A, 0xE6DCC0)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 50, 35, Defense.FLEE)
                .strike(7, 20)
                .famousFor(SourceType.EGGSHELL)
                .varies(0.85, 1.15)
                .homes()
                .render(0.59F, 0.9F);
        dino("buitreraptor", Clade.THEROPOD)
                .size(1.5, 0.55, 0.36, 0.88, 0.26)
                .body(3, 11.2, 3)
                .egg(EggSize.SMALL, 6000, 0x3A3E5C, 0xD8CDB0)
                .life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 65, 50, Defense.FLEE)
                .strike(4, 14)
                .famousFor(SourceType.TOOTH)
                .probes()
                .render(0.224F, 0.3F);
        dino("neovenator", Clade.THEROPOD)
                .size(7.5, 2.1, 1.35, 0.92, 0.7)
                .body(1000, 8.9, 17)
                .egg(EggSize.MEDIUM, 11500, 0x3A4438, 0xD98A3C)
                .life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.CATHEMERAL, 42, 36, Defense.FIGHT)
                .strike(6, 18)
                .famousFor(SourceType.BONE)
                .eases()
                .render(0.62F, 1.0F);
        dino("zuul", Clade.ORNITHISCHIAN)
                .size(6.0, 1.75, 1.75, 0.50, 0.45)
                .body(2500, 5.6, 14)
                .armor(16)
                .egg(EggSize.MEDIUM, 10500, 0x3A2C22, 0xE0A070)
                .life(Diet.HERBIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 25, 18, Defense.STAND)
                .strike(8, 26)
                .famousFor(SourceType.SKIN_FEATHER)
                .clubs()
                .duels()
                .batters()
                .render(0.8F, 1.3F);
        dino("scelidosaurus", Clade.ORNITHISCHIAN)
                .size(4.0, 0.8, 0.95, 0.50, 0.45)
                .body(270, 6.0, 15)
                .armor(10)
                .egg(EggSize.MEDIUM, 8000, 0x3E6A3A, 0xD87A3A)
                .life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 28, 20, Defense.STAND)
                .strike(4, 20)
                .famousFor(SourceType.SKIN_FEATHER)
                .clubs()
                .sheds()
                .render(0.62F, 1.3F);
        dino("yi", Clade.THEROPOD)
                .size(0.6, 0.26, 0.28, 0.85, 0.3)
                .body(0.38, 4.6, 1)
                .egg(EggSize.SMALL, 4200, 0x1E1A1C, 0xD8823A)
                .life(Diet.CARNIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 80, 45, Defense.FLEE)
                .strike(2, 12)
                .famousFor(SourceType.SKIN_FEATHER)
                .perches()
                .lends()
                .render(0.1235F, 0.1F);
        // </new dinos>
    }

    private NewDinos() {}

    public static Collection<NewDino> all() {
        return ALL.values();
    }

    @Nullable
    public static NewDino get(String id) {
        return ALL.get(id);
    }

    public static boolean eats(String id, Diet diet) {
        NewDino d = ALL.get(id);
        return d != null && d.diet == diet;
    }

    /** Browses with its arms: leaves first, and the "eat" animation reaches up instead of down. */
    public static boolean browses(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.browser;
    }

    /** Warns whoever comes too close before it attacks (DinoWarnGoal). */
    public static boolean warns(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.warner;
    }

    /** Bites that cut: the prey bleeds, and the hunter steps back and waits before the next one (DinoHuntGoal). */
    public static boolean slashes(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.slasher;
    }

    /** Builds an earth nest in a colony, keeps the eggs warm and feeds the young (DinoNestGoal). */
    public static boolean nests(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.nester;
    }

    /** Digs its nest with the hind feet, in ground that something hot warms (tag warm_ground); there the eggs need no plants. The young leave the nest at once (DinoNestGoal, DinoNestBlockEntity). */
    public static boolean bakes(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.baker;
    }

    /** Lays its eggs in a ring, several females into one, and sits in the middle with the wings over them; the young shelter there too (DinoBroodGoal, RingNestBlock). */
    public static boolean broods(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.brooder;
    }

    /** Opens wooden doors at night (DinoOutwitGoal) and learns to dodge whoever has hit it (DinoWits). */
    public static boolean outwits(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.outwitter;
    }

    /** Locks horns with rivals and shoves; a hunter that comes from the front is caught by the head as well (DinoLockGoal). */
    public static boolean locks(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.locker;
    }

    /** From the middle of an adult to the point where the heads meet, in blocks (clips lock and lockb). */
    public static double lockReach(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.lockAhead;
    }

    /** Rival males blow up the skin over the nose at each other; blocks between the middles of two grown ones face to face (DinoBalloonGoal); 0 = does not. Needs the bone sac and the clip balloon. */
    public static double balloonApart(String id) {
        NewDino d = get(id);
        return d == null ? 0.0D : d.balloonApart;
    }

    public static boolean balloons(String id) {
        return balloonApart(id) > 0.0D;
    }

    /** Hangs plants on its horns to impress its kind; blocks from its middle to the horns in the clip thrash (DinoAdornGoal, DinoTrims); 0 = does not. Needs the bones trim, l_trim0, r_trim0, l_trim1, r_trim1. */
    public static double adornReach(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.adornAhead;
    }

    /** Lifts light prey in its jaws, shakes it and throws it, heavier prey together with its partner (DinoHoist). */
    public static boolean hoists(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.hoister;
    }

    /** Throws itself aside in flight; blows from behind mostly catch its ringed tail (DinoJink). */
    public static boolean jinks(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.jinker;
    }

    /** Opens logs, dead bushes and banks of earth with its claws and laps up the termites (DinoTermiteGoal): reach of the claws in widths of the body; 0 = does not. */
    public static double termites(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.termiteReach;
    }

    /** Takes silverfish out of stone, berries from bushes and grubs from the ground with its front teeth (DinoPluckGoal). */
    public static boolean plucks(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.plucker;
    }

    /** Keeps company with long-necked giants, eats what they drop and guards their young (DinoEscortGoal). */
    public static boolean escorts(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.escort;
    }

    /** The pack takes turns behind running prey until it can no more (DinoRelayGoal). */
    public static boolean relays(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.relayer;
    }

    /** The herd smells rain before it falls and stands out the storm on the highest ground nearby (DinoRefugeGoal). */
    public static boolean climbs(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.climber;
    }

    /** The herd keeps one watering place, walks there and back in single file and wears a trail (DinoTrailGoal). */
    public static boolean trails(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.trailer;
    }

    /** Flees with the white side of its tail up; when the tail drops, the hunter loses it (DinoFlagGoal). Its young run after anything white (DinoFollowWhiteGoal); needs the clips flag, startle and jink. */
    public static boolean flags(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.flagger;
    }

    /** The whole herd bolts as one, runs over what is small and outlasts its hunters (DinoStampedeGoal). */
    public static boolean stampedes(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.stampeder;
    }

    /** Stands side on between its young and an enemy and drives the spine of its shoulder in (DinoFlankGoal). */
    public static boolean flanks(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.flanker;
    }

    /** Hooks its claws into prey that it has bitten and holds on; what struggles bleeds more (DinoHook). */
    public static boolean hooks(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.hooker;
    }

    /** Rakes the ground, then runs at its enemy with the head down (DinoChargeGoal); its "stalk" animation is that gallop. */
    public static boolean charges(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.charger;
    }

    /** Lifts its hatchling in its jaws and carries it out of danger or home (DinoCradleGoal); needs the clips nuzzle, carry, lay and caress. */
    public static boolean cradles(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.cradler;
    }

    /** Swallows stones that grind its food (DinoGizzardGoal); needs the clip gulp. */
    public static boolean grinds(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.grinder;
    }

    /** Digs a well when there is no water near (DinoDelveGoal, DinoWells); needs the clip delve. */
    public static boolean delves(String id) {
        NewDino d = get(id);
        return d != null && d.delver;
    }

    /** Tears big bodies open and flings pieces aside (DinoRipGoal); needs the clip rip. */
    public static boolean rips(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.ripper;
    }

    /** Opens wings and tail to scare insects out of the grass and runs them down (DinoFlushGoal); needs the clip flush. */
    public static boolean flushes(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.flusher;
    }

    /** Rivals crash their necks together (DinoDisputeGoal), a blow of the neck floors a smaller hunter (DinoWhip) and the tail cracks like a whip (DinoGuardGoal); needs the clips headbutt and display. */
    public static boolean smashes(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.smasher;
    }

    /** Rivals stand side by side, head to tail, and hit each other's flank with the club of the tail (DinoDisputeGoal); needs the clip headbutt. */
    public static boolean duels(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.dueller;
    }

    /** Rivals bite each other in the face and keep the marks for life (DinoDisputeGoal); needs the clip headbutt and the textures scar/1 to scar/3. */
    public static boolean scars(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.scarred;
    }

    /** Pumps blood into the skin of its frill until two false eyes light up, and the hunter in front of it jumps back (DinoBlushGoal); needs the clip blush and the textures in blush/. */
    public static boolean blushes(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.blusher;
    }

    /** Wades into shallow water, stirs the bottom with a foot and snaps up the fish that bolt (DinoStirGoal); needs the clips stir and catch. */
    public static boolean stirs(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.stirrer;
    }

    /** Waits with the snout over shallow water and nets a mouthful of fish between jaws that bow outwards, for its young too (DinoScoopGoal); needs the clips watch, scoop and disgorge. */
    public static boolean scoops(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.scooper;
    }

    /** How far apart two rivals or a pair stop, face to face; 0 = by their width. */
    public static double noses(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.noses;
    }

    /** From its middle to its jaws when it hauls at a body with another one (DinoTugGoal), in metres, grown up; 0 = does not. Needs the clips tug and toss. */
    public static double tugReach(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.tugReach;
    }

    /** From middle to middle, along the body and sideways, when two of them clean each other's necks (DinoGroomGoal); 0 = does not. Needs the clip groom. */
    public static double groomAhead(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.groomAhead;
    }

    public static double groomAside(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.groomAside;
    }

    /** Follows the trail of prey it does not see (DinoTrackGoal). */
    public static boolean tracks(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.tracker;
    }

    /** Waits beside pits of mud and hauls out what is stuck in them (DinoMireGoal, DinoWrest, MireBlock); needs the clips watch and wrest. */
    public static boolean mires(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.mirer;
    }

    /** Lifts livestock over the fence with arms and jaws (DinoSnatchGoal); needs the clips snatch, carry and lay. */
    public static boolean snatches(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.snatcher;
    }

    /** Bathes in dust, which hides it and blinds whoever bites (DinoDustGoal); needs the clip dustbath and the textures dust/male and dust/female. */
    public static boolean dusts(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.duster;
    }

    /** Takes a mate for life: dances with it, defends it, mourns it (DinoPairGoal, DinoBond); needs the clips dance and mourn. */
    public static boolean pairs(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.pairer;
    }

    public static double pairAhead(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.pairAhead;
    }

    /** Digs for roots with its hands and pulls them out with its tusks, also in a garden without a fence (DinoRootGoal); needs the clips dig and pluck. */
    public static boolean roots(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.rooter;
    }

    /** Runs, but whirls round with bristles up and tusks bare when it is all but caught (DinoRattleGoal, BaseDinoEntity#hurt). */
    public static boolean rattles(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.rattler;
    }

    /** Bows its neck so that the spines point at the enemy, and pricks whoever bites from the front (DinoBristleGoal, BaseDinoEntity#hurt). */
    public static boolean bristles(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.bristler;
    }

    /** Waits in ambush, leaps from afar, knocks the prey down and holds it under its feet; two together hold bigger prey (DinoHuntGoal). */
    public static boolean pounces(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.pouncer;
    }

    /** Turns its rump on the enemy and sweeps its spiked tail over everything behind it (DinoSweepGoal). */
    public static boolean sweeps(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.sweeper;
    }

    /** Its tail ends in a club: the same stand as sweeps(), but the blow is blunt and low and breaks a leg instead of cutting (DinoSweepGoal). */
    public static boolean clubs(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.clubber;
    }

    /** The blades of its tail shut against its flank like scissors: the same stand as sweeps(), but it holds one leg and cuts it, and whoever leaps on its back is spiked (DinoSweepGoal). */
    public static boolean shears(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.shearer;
    }

    /** Sounds the alarm through its crest when it sees a hunter, for all plant eaters around (DinoBoomGoal). */
    public static boolean booms(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.boomer;
    }

    /** Calls for its herd when it is lost, is answered, and comes to a goat horn (DinoAnswerGoal). */
    public static boolean answers(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.answerer;
    }

    /** Sings with two voices in a choir at dawn and dusk and repeats tunes played on note blocks (DinoSingGoal). */
    public static boolean sings(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.singer;
    }

    /** Presses itself to the ground when attacked, plates and spines outside, and gets up only to shove (DinoHunkerGoal); its "display" clip is that pose. */
    public static boolean hunkers(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.hunkerer;
    }

    /** Eats ferns and nothing else as long as it is not starving, and sows them where it goes (DinoEatGoal, DinoSower). */
    public static boolean ferns(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.ferner;
    }

    /** Drags its kill backwards to a hidden place before it eats (DinoStashGoal). */
    public static boolean stashes(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.stasher;
    }

    /** Snaps at its enemy and does not let go: small ones are locked in its beak until it is hit (DinoClampGoal). */
    public static boolean clamps(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.clamper;
    }

    /** Turns its flank to the low sun; once warm it is faster (DinoBaskGoal). */
    public static boolean basks(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.basker;
    }

    /** Turns its side to a hunter so that the sail makes it look huge; the hunter hesitates and may leave (DinoLoomGoal). */
    public static boolean looms(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.loomer;
    }

    /** Fishes standing still at the edge of the water, like a heron (DinoAngleGoal). */
    public static boolean angles(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.angler;
    }

    /** Wades into shallow water, stirs up the bottom and brings things up (DinoDredgeGoal). */
    public static boolean dredges(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.dredger;
    }

    /** When a hunter comes, the herd closes a ring around its young (DinoRingGoal). */
    public static boolean rings(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.ringer;
    }

    /** Waits beside the kill of a bigger hunter, tears a piece off and runs (DinoStealGoal). */
    public static boolean steals(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.thief;
    }

    /** So heavy that the ground shakes under its feet: small animals make way and its stamp throws hunters over (DinoTread). */
    public static boolean treads(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.treader;
    }

    /** Settles quarrels by showing its crest face to face; the lesser one bows and leaves (DinoFlauntGoal). */
    public static boolean flaunts(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.flaunter;
    }

    /** Eats berries and flowers and sows them with its dung (DinoOrchardGoal); hides from hunters in the thorns that grow of it (DinoThicketGoal). Needs the clips sow and thicket. */
    public static boolean orchards(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.gardener;
    }

    /** The points of its tail spikes break off in big hunters (DinoSplinter) and it scrapes the spikes on trees (DinoHoneGoal). Needs the clips wrench and hone, the bones l_tip0, r_tip0, l_tip1, r_tip1, and sweeps(). */
    public static boolean splinters(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.honeBack > 0.0D;
    }

    /** Blocks from its middle to the right and to the rear, to where the spikes touch the trunk in the clip hone. */
    public static double honeAside(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.honeAside;
    }

    public static double honeBack(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.honeBack;
    }

    /** Stands between a hunter and the hunted, players too, and sweeps with the tail (DinoBulwarkGoal). Needs the clips bulwark and swat, the hunter on the left. */
    public static boolean bulwarks(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.bulwark;
    }

    /** Cracks bones with its back teeth, also those a player gives it, leaves bone meal and hunts skeletons (DinoCrackGoal). Needs the clip crack and the bone gift. Blocks from its middle to its snout when it picks something up; 0 = does not. */
    public static double cracks(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.crackAhead;
    }

    /** Steps in front of whoever is shot at and throws arrows and fireballs back with the frill (DinoParryGoal). Needs the clips shield and parry. */
    public static boolean parries(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.parry;
    }

    /** Stamps on spiders, silverfish and endermites and swallows them; no poison harms it (DinoStampGoal). Needs the clip stamp and the bone gift on the head. */
    public static boolean stamps(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.stamper;
    }

    /** Lifts players onto walls and its young up to the leaves with the hump of its nose (DinoBoostGoal). Needs the clips stoop and boost. */
    public static boolean boosts(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.boost;
    }

    /** Shuts the way into a shelter with the lid over its hips at night (DinoPlugGoal). Needs the clips plug and slam. */
    public static boolean plugs(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.plug;
    }

    /** Cuts meals from living giants in a group, one of them being the bait (DinoCarveGoal). Needs the clips bait and carve and the bone gift on the head. */
    public static boolean carves(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.carver;
    }

    /** Calls out the leader of a gang of monsters to a duel, and bows to whoever wears a golden helmet (DinoDethroneGoal). Needs the clips challenge, joust and homage. */
    public static boolean jousts(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.jouster;
    }

    /** Rakes up litter that lies about, carries it on its claws to a composter or digs it in at a crop (DinoCompostGoal). Needs the clips rake and heap and the bone gift on a hand. */
    public static boolean composts(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.composter;
    }

    /** Grinds flowers, cane, pumpkins and logs that a player hands to it and spits the paste out again (DinoMillGoal). Needs the clips mill and spit and the bone gift on the head. */
    public static boolean mills(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.miller;
    }

    /** Leads a player who shows it a compass home, to a lodestone or to where that player died (DinoHomeGoal). Needs the clips scout and recall. */
    public static boolean homes(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.homer;
    }

    /** Hears silverfish in the stone, draws them out with its snout and leaves the stone clean; also probes soft ground (DinoProbeGoal). Needs the clips hearken and probe. */
    public static boolean probes(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.prober;
    }

    /** Lifts brittle blocks out whole for a player who shows it a feather and looks at them (DinoEaseGoal). Needs the clips feel and ease and the bone gift on the head. */
    public static boolean eases(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.easer;
    }

    /** Breaks a tunnel with the club of its tail for a player who shows it a pickaxe and looks at a wall (DinoBatterGoal). Needs the clips heft and batter. */
    public static boolean batters(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.batterer;
    }

    /** Rubs the old horn off its armour on a log; the flakes mend the armour of a player who shows it a worn piece (DinoShedGoal). Needs the clips scuff and molt. */
    public static boolean sheds(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.shedder;
    }

    /** Climbs on the back of a player for a spider eye and spreads its wings when they fall (DinoLendGoal). Needs the clips perched and lift. */
    public static boolean lends(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.lender;
    }

    /** Lets dew and rain run together on its plates and shakes the water over fires, fields and whoever burns; fills bottles and buckets (DinoDewGoal). Needs the clips gather and drench. */
    public static boolean dews(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.dewer;
    }

    /** Plucks monsters off their mounts, hunts small quick ones and draws arrows out of a player who asks with an empty hand (DinoTweezeGoal). Needs the clips unseat and tweeze. */
    public static boolean tweezes(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.tweezer;
    }

    /** Bites once, lets go and waits until its venom has put the prey to sleep; also bites a glass bottle or arrows held out to it (DinoVenomGoal). Needs the clips envenom and bide. */
    public static boolean envenoms(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.venomous;
    }

    /** Draws the lightning of a storm to its spines and gives it back as a shock (DinoAttractGoal). Needs the clips attract and discharge. */
    public static boolean attracts(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.attractor;
    }

    /** Takes meat as a tribute and keeps monsters and other hunters away from that place for it (DinoReignGoal). Needs the clips demand and edict. */
    public static boolean reigns(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.king;
    }

    /** Looks for fossils for a player who shows it a brush (DinoUnearthGoal). Needs the clips track, dig and hail. Blocks from its middle to its hands in the clip dig; 0 = does not. */
    public static double unearths(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.unearthAhead;
    }

    /** Curls round whoever crouches beside it in the cold or at night (DinoCoilGoal). Needs the clip coil. Blocks from its hips to the middle of the ring, to its left; 0 = does not. */
    public static double coils(String id) {
        NewDino d = get(id);
        return d == null ? 0.0D : d.coilAside;
    }

    /** Plants the torches a player gives it where it is dark (DinoLightGoal). Needs the clips sense and plant and the bone gift. Blocks from its middle to its mouth in the clip plant; 0 = does not. */
    public static double lights(String id) {
        NewDino d = get(id);
        return d == null ? 0.0D : d.lightAhead;
    }

    /** Takes the scent of a plant from a player and leads to another one of its kind (DinoScentGoal). Needs the clips savor and track. Blocks from its middle to its nose in the clip sniff; 0 = does not. */
    public static double scents(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.scentAhead;
    }

    /** Pushes the minecart a player sits in with its flat head and ends with a butt (DinoShoveGoal). Needs the clip shove. Blocks from its middle to the flat of the skull in that clip; 0 = does not. */
    public static double shoves(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.shoveAhead;
    }

    /** Hungry, it calls an armed player or a bigger hunter, leads it to prey and wants its share (DinoLeadGoal). Needs the clips beckon and point. */
    public static boolean leads(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.leader;
    }

    /** Races whoever runs beside it and crosses in front when it has won; wings only when grown (DinoRaceGoal). Needs the clips race and waltz. */
    public static boolean races(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.racer;
    }

    /** Blocks from the middle of a grown one to its beak at the foot of a trunk: hungry, it fells a small tree together with others (DinoFellGoal). 0 = does not. Needs the clip gnaw. */
    public static double fells(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.fellAhead;
    }

    /** The herd swims over to the far shore, the young beside the grown ones, and carries a player who has fed one of them (DinoCrossGoal). Needs the clips swim and shake. */
    public static boolean crosses(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.crosser;
    }

    /** The male courts with a gift of food, and brings something to a player who has fed him (DinoWooGoal). Needs the clip offer and the bone gift. */
    public static boolean woos(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.wooer;
    }

    /** Freezes in cover when it sees a hunter, which then loses sight of it (DinoHideGoal). */
    public static boolean hides(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.hider;
    }

    /** Flutters up into trees in short bursts, sleeps and keeps watch there and glides down again (DinoPerchGoal). */
    public static boolean perches(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.percher;
    }

    /** Hunts in a family: one scares the prey towards the others, that lie in wait (DinoDriveGoal). */
    public static boolean drives(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.driver;
    }

    /** Grazes in straight lanes with the mouth swinging at the ground, side by side with its herd (DinoMowGoal); its "stalk" animation is that walk. */
    public static boolean mows(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.mouthAhead > 0.0D;
    }

    /** Metres from the middle of a grown one to its mouth when it mows. */
    public static double mouthAhead(String id) {
        NewDino d = ALL.get(id);
        return d == null ? 0.0D : d.mouthAhead;
    }

    /** Plays the cripple to lead a hunter away from its young (DinoFeignGoal). */
    public static boolean feigns(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.feigner;
    }

    /** Short of food it hunts and eats the smaller ones of its own kind (DinoDevourGoal). */
    public static boolean devours(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.devourer;
    }

    /** Bites whole branches off and eats tough low plants, cactus too; the soft leaves are left to its young (DinoPruneGoal). */
    public static boolean prunes(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.pruner;
    }

    /** Pulls branches down with its hands; some of the leaves fall for the others (DinoPullGoal). */
    public static boolean pulls(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.puller;
    }

    /** Size of this animal against the usual one of its species, always the same for one animal (varies). */
    public static double ownSize(String id, java.util.UUID who) {
        NewDino d = ALL.get(id);
        if (d == null || d.smallest == d.largest) return 1.0D;
        long bits = who.getLeastSignificantBits() * 0x9E3779B97F4A7C15L;
        return d.smallest + (d.largest - d.smallest) * ((bits >>> 40) / (double) (1 << 24));
    }

    /** Feeds without a step: only the long neck goes from plant to plant (DinoCraneGoal). */
    public static boolean cranes(String id) {
        NewDino d = ALL.get(id);
        return d != null && d.neckReach > 0.0D;
    }

    private static NewDino dino(String id, Clade clade) {
        NewDino d = new NewDino(id, clade);
        ALL.put(id, d);
        return d;
    }

    public static final class NewDino {
        public final String id;
        public final Clade clade;
        public double length, height, width, eye, hatchling, neckAhead, neckUp, neckReach, mouthAhead, topSpeed, health, damage, mass, armor;
        public EggSize egg = EggSize.MEDIUM;
        public int incubation = 9000, curiosity = 40, playfulness = 30, strikeTick = 4, strikePause = 20, eggColor, eggSpots;
        public Diet diet = Diet.HERBIVORE;
        public Social social = Social.SOLITARY;
        public Hunt hunt = Hunt.NONE;
        public Activity activity = Activity.DIURNAL;
        public Defense defense = Defense.STAND;
        public float scale = 1.0F, shadow = 1.0F;
        public boolean lender, shedder, batterer, easer, prober, homer, miller, composter, crosser, flagger, browser, warner, slasher, charger, bristler, pouncer, sweeper, clubber, shearer, boomer, answerer, singer, hunkerer, ferner, stasher, clamper, basker, loomer, angler, puller, dredger, ringer, thief, treader, flaunter, hider, gardener, wooer, driver, percher, hoister, hooker, flanker, stampeder, plucker, jinker, trailer, climber, relayer, escort, feigner, devourer, pruner, locker, outwitter, nester, rooter, stirrer, blusher, cradler, scarred, grinder, dueller, rattler, flusher, ripper, delver, smasher, scooper, pairer, duster, tracker, baker, rearer, mirer, snatcher, brooder, bulwark, parry, carver, king, attractor, venomous, tweezer, jouster, dewer, stamper, plug, boost;
        public double smallest = 1.0D, largest = 1.0D, pullAhead, pullHigh;
        public double hookSpot, hookReach;
        public boolean racer, leader;
        public double fellAhead, pruneAhead, pruneHigh, cropAhead, cropHigh, grindAhead, ripReach, delveAhead, scoopAhead, pairAhead, noses, termiteReach, groomAhead, groomAside, tugReach, lockAhead, balloonApart, adornAhead, honeAside, honeBack, shoveAhead, scentAhead, crackAhead, unearthAhead, coilAside, lightAhead, torchAhead, torchHigh;
        @Nullable
        public SourceType signature;

        private NewDino(String id, Clade clade) {
            this.id = id;
            this.clade = clade;
        }

        /** Metres; eye = share of the height. */
        NewDino size(double length, double height, double width, double eye, double hatchling) {
            this.length = length;
            this.height = height;
            this.width = width;
            this.eye = eye;
            this.hatchling = hatchling;
            return this;
        }

        /** Health = 20 x (mass / 70)^0.4, as for every other species; speed in m/s. */
        NewDino body(double mass, double topSpeed, double damage) {
            this.mass = mass;
            this.topSpeed = topSpeed;
            this.damage = damage;
            this.health = Math.round(20.0D * Math.pow(mass / 70.0D, 0.4D));
            return this;
        }

        NewDino armor(double armor) {
            this.armor = armor;
            return this;
        }

        NewDino egg(EggSize egg, int incubation, int color, int spots) {
            this.egg = egg;
            this.incubation = incubation;
            this.eggColor = color;
            this.eggSpots = spots;
            return this;
        }

        NewDino life(Diet diet, Social social, Hunt hunt, Activity activity, int curiosity, int playfulness, Defense defense) {
            this.diet = diet;
            this.social = social;
            this.hunt = hunt;
            this.activity = activity;
            this.curiosity = curiosity;
            this.playfulness = playfulness;
            this.defense = defense;
            return this;
        }

        /** Tick at which the attack animation lands (anim.py prints it) and the wait until the next one. */
        NewDino strike(int tick, int pause) {
            this.strikeTick = tick;
            this.strikePause = pause;
            return this;
        }

        NewDino render(float scale, float shadow) {
            this.scale = scale;
            this.shadow = shadow;
            return this;
        }

        /** The material its DNA is three times as likely to come from. */
        NewDino famousFor(SourceType signature) {
            this.signature = signature;
            return this;
        }

        NewDino browses() {
            this.browser = true;
            return this;
        }

        NewDino slashes() {
            this.slasher = true;
            return this;
        }

        NewDino nests() {
            this.nester = true;
            return this;
        }

        NewDino broods() {
            this.brooder = true;
            return this;
        }

        NewDino bakes() {
            this.baker = true;
            return this;
        }

        /** Its "crunch" animation rises on the hind legs, with the tail on the ground, before the bite: longer clips (DinoPruneGoal). */
        NewDino rears() {
            this.rearer = true;
            return this;
        }

        NewDino outwits() {
            this.outwitter = true;
            return this;
        }

        /** apart: blocks between the middles of two grown ones with their noses a step apart, measured on the model. */
        NewDino balloons(double apart) {
            this.balloonApart = apart;
            return this;
        }

        /** ahead: blocks from the middle of a grown one to where the heads meet, measured on the model. */
        NewDino locks(double ahead) {
            this.locker = true;
            this.lockAhead = ahead;
            return this;
        }

        /** ahead: blocks from the middle of a grown one to its horns in the bush, measured on the model. */
        NewDino adorns(double ahead) {
            this.adornAhead = ahead;
            return this;
        }

        NewDino hoists() {
            this.hoister = true;
            return this;
        }

        NewDino cradles() {
            this.cradler = true;
            return this;
        }

        /** ahead: blocks from the middle of a grown one to its lips on the ground, measured on the model. */
        NewDino grinds(double ahead) {
            this.grinder = true;
            this.grindAhead = ahead;
            return this;
        }

        /** reach: blocks from the middle of a grown one to its jaws in the clip, measured on the model. */
        /** How far ahead of its middle the horn meets the ground, in metres, grown up. */
        NewDino delves(double ahead) {
            this.delver = true;
            this.delveAhead = ahead;
            return this;
        }

        NewDino rips(double reach) {
            this.ripper = true;
            this.ripReach = reach;
            return this;
        }

        NewDino flushes() {
            this.flusher = true;
            return this;
        }

        NewDino smashes() {
            this.smasher = true;
            return this;
        }

        NewDino duels() {
            this.dueller = true;
            return this;
        }

        NewDino scars() {
            this.scarred = true;
            return this;
        }

        NewDino blushes() {
            this.blusher = true;
            return this;
        }

        /** From middle to middle when two of them stand nose to nose, in metres, grown up; without it they come as close as their width allows. */
        NewDino noses(double apart) {
            this.noses = apart;
            return this;
        }

        /** Cleans the neck of a companion: how far ahead of it and how far to its right that one stands, in metres, grown up. */
        NewDino grooms(double ahead, double aside) {
            this.groomAhead = ahead;
            this.groomAside = aside;
            return this;
        }

        /** Tug-of-war over a body, or over a bone with a player: how far ahead of its middle the jaws hold on, in metres, grown up. */
        NewDino tugs(double ahead) {
            this.tugReach = ahead;
            return this;
        }

        NewDino dusts() {
            this.duster = true;
            return this;
        }

        NewDino snatches() {
            this.snatcher = true;
            return this;
        }

        NewDino mires() {
            this.mirer = true;
            return this;
        }

        NewDino tracks() {
            this.tracker = true;
            return this;
        }

        /** From its middle to a hand's breadth before the bill, standing, in metres, grown up. */
        NewDino pairs(double ahead) {
            this.pairer = true;
            this.pairAhead = ahead;
            return this;
        }

        /** How far ahead of its middle the jaws close under water, in metres, grown up. */
        NewDino scoops(double ahead) {
            this.scooper = true;
            this.scoopAhead = ahead;
            return this;
        }

        NewDino stirs() {
            this.stirrer = true;
            return this;
        }

        NewDino roots() {
            this.rooter = true;
            return this;
        }

        NewDino rattles() {
            this.rattler = true;
            return this;
        }

        /** Place of the claws in the "termites" animation, in widths of the body ahead of the hips. */
        NewDino termites(double reach) {
            this.termiteReach = reach;
            return this;
        }

        NewDino plucks() {
            this.plucker = true;
            return this;
        }

        NewDino jinks() {
            this.jinker = true;
            return this;
        }

        NewDino escorts() {
            this.escort = true;
            return this;
        }

        NewDino relays() {
            this.relayer = true;
            return this;
        }

        NewDino climbs() {
            this.climber = true;
            return this;
        }

        NewDino trails() {
            this.trailer = true;
            return this;
        }

        NewDino flags() {
            this.flagger = true;
            return this;
        }

        NewDino stampedes() {
            this.stampeder = true;
            return this;
        }

        NewDino flanks() {
            this.flanker = true;
            return this;
        }

        /** Both in blocks from the feet of an adult, measured on the model: middle of the prey held in the "hook" clip, grip in the "cling" clip. */
        NewDino hooks(double spot, double reach) {
            this.hooker = true;
            this.hookSpot = spot;
            this.hookReach = reach;
            return this;
        }

        NewDino bristles() {
            this.bristler = true;
            return this;
        }

        NewDino pounces() {
            this.pouncer = true;
            return this;
        }

        NewDino sweeps() {
            this.sweeper = true;
            return this;
        }

        NewDino clubs() {
            this.sweeper = true;
            this.clubber = true;
            return this;
        }

        NewDino shears() {
            this.sweeper = true;
            this.shearer = true;
            return this;
        }

        NewDino booms() {
            this.boomer = true;
            return this;
        }

        NewDino sings() {
            this.singer = true;
            return this;
        }

        NewDino answers() {
            this.answerer = true;
            return this;
        }

        NewDino hunkers() {
            this.hunkerer = true;
            return this;
        }

        NewDino ferns() {
            this.ferner = true;
            return this;
        }

        NewDino stashes() {
            this.stasher = true;
            return this;
        }

        /** Metres of the adult: where the neck starts, ahead of the middle and above the ground, and from there to the mouth (anim.py prints them). */
        NewDino cranes(double ahead, double up, double reach) {
            this.neckAhead = ahead;
            this.neckUp = up;
            this.neckReach = reach;
            return this;
        }

        NewDino mows(double mouthAhead) {
            this.mouthAhead = mouthAhead;
            return this;
        }

        NewDino clamps() {
            this.clamper = true;
            return this;
        }

        NewDino basks() {
            this.basker = true;
            return this;
        }

        NewDino looms() {
            this.loomer = true;
            return this;
        }

        NewDino angles() {
            this.angler = true;
            return this;
        }

        NewDino pulls() {
            return pulls(2.0D, 4.0D);
        }

        /** Place of the hands in the "pull" animation, in blocks ahead of the hips and above the ground. */
        NewDino pulls(double ahead, double high) {
            this.puller = true;
            this.pullAhead = ahead;
            this.pullHigh = high;
            return this;
        }

        /** Place of the mouth in the "crunch" and the "crop" animation, in blocks ahead of the hips and above the ground. */
        NewDino prunes(double ahead, double high, double lowAhead, double lowHigh) {
            this.pruner = true;
            this.pruneAhead = ahead;
            this.pruneHigh = high;
            this.cropAhead = lowAhead;
            this.cropHigh = lowHigh;
            return this;
        }

        NewDino devours() {
            this.devourer = true;
            return this;
        }

        NewDino feigns() {
            this.feigner = true;
            return this;
        }

        NewDino dredges() {
            this.dredger = true;
            return this;
        }

        NewDino rings() {
            this.ringer = true;
            return this;
        }

        NewDino steals() {
            this.thief = true;
            return this;
        }

        NewDino parries() {
            this.parry = true;
            return this;
        }

        NewDino stamps() {
            this.stamper = true;
            return this;
        }

        NewDino boosts() {
            this.boost = true;
            return this;
        }

        NewDino plugs() {
            this.plug = true;
            return this;
        }

        NewDino jousts() {
            this.jouster = true;
            return this;
        }

        NewDino composts() {
            this.composter = true;
            return this;
        }

        NewDino mills() {
            this.miller = true;
            return this;
        }

        NewDino homes() {
            this.homer = true;
            return this;
        }

        NewDino probes() {
            this.prober = true;
            return this;
        }

        NewDino eases() {
            this.easer = true;
            return this;
        }

        NewDino batters() {
            this.batterer = true;
            return this;
        }

        NewDino sheds() {
            this.shedder = true;
            return this;
        }

        NewDino lends() {
            this.lender = true;
            return this;
        }

        NewDino dews() {
            this.dewer = true;
            return this;
        }

        NewDino tweezes() {
            this.tweezer = true;
            return this;
        }

        NewDino envenoms() {
            this.venomous = true;
            return this;
        }

        NewDino attracts() {
            this.attractor = true;
            return this;
        }

        NewDino reigns() {
            this.king = true;
            return this;
        }

        NewDino carves() {
            this.carver = true;
            return this;
        }

        NewDino bulwarks() {
            this.bulwark = true;
            return this;
        }

        NewDino treads() {
            this.treader = true;
            return this;
        }

        NewDino flaunts() {
            this.flaunter = true;
            return this;
        }

        NewDino drives() {
            this.driver = true;
            return this;
        }

        NewDino perches() {
            this.percher = true;
            return this;
        }

        NewDino orchards() {
            this.gardener = true;
            return this;
        }

        NewDino splinters(double aside, double back) {
            this.honeAside = aside;
            this.honeBack = back;
            return this;
        }

        /** ahead: blocks from the middle of a grown one to its snout on tick 10 of the "crack" clip, measured on the model. */
        NewDino cracks(double ahead) {
            this.crackAhead = ahead;
            return this;
        }

        /** ahead: blocks from the middle of a grown one to its nose in the "sniff" clip, measured on the model. */
        NewDino unearths(double ahead) {
            this.unearthAhead = ahead;
            return this;
        }

        /** ahead: to its mouth when it plants; walkAhead, walkHigh: where its mouth is when it walks. */
        NewDino lights(double ahead, double walkAhead, double walkHigh) {
            this.lightAhead = ahead;
            this.torchAhead = walkAhead;
            this.torchHigh = walkHigh;
            return this;
        }

        /** aside: from its hips to the middle of the ring in the clip coil, measured on the model. */
        NewDino coils(double aside) {
            this.coilAside = aside;
            return this;
        }

        NewDino scents(double ahead) {
            this.scentAhead = ahead;
            return this;
        }

        NewDino shoves(double ahead) {
            this.shoveAhead = ahead;
            return this;
        }

        NewDino leads() {
            this.leader = true;
            return this;
        }

        NewDino races() {
            this.racer = true;
            return this;
        }

        /** ahead: blocks from the middle of a grown one to its beak in the "gnaw" clip, measured on the model. */
        NewDino fells(double ahead) {
            this.fellAhead = ahead;
            return this;
        }

        NewDino crosses() {
            this.crosser = true;
            return this;
        }

        NewDino woos() {
            this.wooer = true;
            return this;
        }

        NewDino hides() {
            this.hider = true;
            return this;
        }

        /** Grown animals differ in size this much (1 = the size given above). */
        NewDino varies(double smallest, double largest) {
            this.smallest = smallest;
            this.largest = largest;
            return this;
        }

        NewDino charges() {
            this.charger = true;
            return this;
        }

        NewDino warns() {
            this.warner = true;
            return this;
        }
    }
}
