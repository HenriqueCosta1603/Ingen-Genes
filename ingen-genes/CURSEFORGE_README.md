# InGen Genes v2.0.69 — CurseForge Publishing Guide

## Overview (English-First CurseForge Listing)
**InGen Genes** is a prehistoric paleontology and genetics mod for **Minecraft 1.21.1** (NeoForge & Fabric via Architectury).

### Core Features
- **True 72-Nucleotide DNA Engine**: Sequence and edit `A, C, G, T` codons or type numeric gene codes (`100233`, `120121101`, `130001`–`130003`).
- **122 Prehistoric Species**: 100 new real dinosaurs join the first 22, from *Yi qi* (0.6 m) to *Argentinosaurus*, at real size (1 block = 1 m), animated with GeckoLib, growing from hatchlings, each new one with a behaviour of its own.
- **Regional Variants & Sexual Dimorphism**: Desert, Forest, and Arctic fossil markers alter textures (`textures/entity/<species>/<sex>_<variant>.png`) and spawn attributes.
- **Real-World Donors, Vanilla Atavisms, Hybrids & Aberrations**: Collect live DNA from real animals, refine vanilla mobs, fuse hybrids, or push instability past 75% to create Aberrations.

## Required dependencies (mark them as "Required Dependency" on CurseForge)
- Architectury API 13.x
- GeckoLib 4.6.6+ (NeoForge or Fabric build for 1.21.1)
- Fabric only: Fabric API

## How to Build Locally on Windows
1. Unblock `dev.bat` once if Windows SmartScreen warns you:
   `Unblock-File .\dev.bat`
2. Run `dev.bat` (uses native Java 21, builds NeoForge & Fabric separately, skips `-sources.jar`, and copies clean JARs to `dist-curseforge/`).
3. Upload the JARs from `dist-curseforge/` along with `icon.png` (400×400) to CurseForge.
