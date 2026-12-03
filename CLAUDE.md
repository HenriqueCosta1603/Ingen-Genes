# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

InGen Genes is a Minecraft Java mod (mod id `ingen_genes`, package `com.ingen.ingengenes`) about dinosaurs, real genetics (DNA strings, gene codes), fossils and amber. The owner speaks Brazilian Portuguese; code comments, `LEIA_ME.txt` and chat are in pt-BR, while public metadata (mod descriptions, CurseForge listing) should be in English.

**This repo currently holds only `ingen_pilot/`**: an isolated pilot that proves the Architectury build pipeline with a single machine (the DNA Extractor). The full mod (2.0.x line: dinosaurs on GeckoLib, the whole DNA chain, incubators, breeding) lives in a separate local tree on the owner's PC and has not been pushed here yet. Don't assume dino/genetics code exists in this repo.

The empty `.github` and `.circleci` *files* at the repo root are placeholders. The real CI configs are in `ingen_pilot/.github/workflows/build.yml` and `ingen_pilot/.circleci/config.yml`, which GitHub/CircleCI will not pick up unless they are moved to the repo root (and the build paths adjusted to `ingen_pilot/`).

## Stack

- Minecraft 1.21.1, Java 21, Gradle 8.14.3 (wrapper), Architectury Loom (`loom_version` in `gradle.properties`), Architectury API 13.0.8.
- Loaders: NeoForge 21.1.172 and Fabric (loader 0.16.9, Fabric API 0.114.0+1.21.1). Mojang official mappings.
- All versions live in `ingen_pilot/gradle.properties`.

## Build

Run from `ingen_pilot/`. Always build NeoForge first, then Fabric, as separate invocations, so a failure is isolated to one loader:

```bash
./gradlew :neoforge:build --no-daemon
./gradlew :fabric:build --no-daemon
```

- `build-native.sh` / `build-native.bat` do exactly that and tee `build-neoforge.log` / `build-fabric.log`.
- `dev.bat` (Windows) builds, picks the real jar (skipping `-dev`, `-dev-shadow`, `-sources`), deletes old `ingen_genes-neoforge-*.jar` and copies the new one to `%appdata%\.minecraft\mods`.
- Output: `neoforge/build/libs/` and `fabric/build/libs/`, named `ingen_genes-<platform>-<mod_version>+1.21.1.jar`.
- Docker scripts exist, but Docker does not work on the owner's Windows PC; the native Java 21 build is the one actually used.
- In Claude's cloud environment the Forge/Fabric/NeoForge/Maven Central repositories have been blocked, so a full Gradle build usually cannot run here. Builds are verified on the owner's PC (or CI); the usual loop is: owner sends a log or jar, Claude diagnoses, fixes, and ships a new version.

There are no tests or linters. Verification is compiling both loaders and testing in game (see `LEIA_ME.txt` for the manual test: craft the extractor, `/give` a fossil and buffer, wait ~10 s for a Raw DNA Sample).

## Architecture

Three Gradle subprojects, configured almost entirely from the root `build.gradle`:

- `common/`: all game logic, written only against vanilla + Architectury API (`modCompileOnly`). Registration uses Architectury `DeferredRegister`/`RegistrySupplier` in `registry/Mod*.java`; `InGenGenes.init()` calls `.register()` on each of them.
- `neoforge/`, `fabric/`: thin entrypoints that call `InGenGenes.init()` and register client screens via `MenuRegistry.registerScreenFactory` (NeoForge in `FMLClientSetupEvent`, Fabric in the `client` entrypoint). Each has a `gradle.properties` with `loom.platform=...`.

Non-obvious build wiring (each of these was a past build failure, see the table in `LEIA_ME.txt`):

- `architectury-plugin` and shadowJar/`transformProduction*` are **not** used. Platforms include `:common` via `implementation project(':common')` plus `loom { mods { main { sourceSet ... } } }`, and copy common resources with `processResources { from project(':common').sourceSets.main.resources }`.
- The NeoForge maven must be declared inside `neoforge/build.gradle`; the root `subprojects{}` repo is not seen by Loom's `neoForge` configuration.
- Artifact names are `architectury` (common), `architectury-neoforge`, `architectury-fabric`. There is no `architectury-api` artifact.
- Package is `dev.architectury.registry.registries` (plural).
- 1.21 API requirements: every block needs a `MapCodec` + `codec()` override; `CreativeModeTab.builder(Row, int)`.

GUI pattern: `DNAExtractorBlockEntity` implements `Container` and Architectury `ExtendedMenuProvider` (writes its `BlockPos` in `saveExtraData`); `ModMenuTypes` builds the menu with `MenuRegistry.ofExtended`, reading that pos back on the client. Machine logic is a static `serverTick`, with the recipe hardcoded (slot 0 fossil + slot 1 buffer → slot 2 raw DNA, 200 ticks), not a data-driven `RecipeType` yet.

Mod metadata: `neoforge/src/main/resources/META-INF/neoforge.mods.toml` and `fabric/src/main/resources/fabric.mod.json`. Note `fabric.mod.json` uses `${version}` but no `processResources { expand ... }` is configured, so it is not substituted.

## Conventions and project rules

- **Bump the mod version on every delivery**, in all metadata at once: `mod_version` in `gradle.properties`, plus any hardcoded versions in `neoforge.mods.toml`, `fabric.mod.json`, `MANIFEST.MF` and `CHANGELOG.md` when they exist.
- Resources under `common/src/main/resources/assets/ingen_genes/` (models, blockstates, textures, `lang/en_us.json` + `lang/pt_br.json`, add both) and `data/ingen_genes/` (1.21 singular folder names: `recipe/`, `loot_table/`).
- Entity textures (full mod): `textures/entity/<species>/<sex>_<variant>.png`.
- DNA model (full mod): a 72-nucleotide string in 6 loci read as codons. Gene codes: size 100, aggression 110, skin 120, speed 130, night vision 140, regeneration 150. Breed markers like 130001 (forest), 130002 (desert), 130003 (arctic).
- Lessons from the older code: don't build a mob's AI goals before its species is known; `getPersistentData()` doesn't sync to clients by itself; edit `GoalSelector` via an intermediate list.
- Goal: publish on CurseForge running without crashes in the CurseForge app (needs working jars, English metadata, a 400×400+ logo; GeckoLib must be a required dependency once dinos land).
