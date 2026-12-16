#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "=== InGen Genes v2.0.64 :: Architectury Build (MC 1.21.1) ==="
echo "Assets (textures/models) are committed. To regenerate: python3 scripts/pipeline/build_all.py (needs Pillow + numpy)"

if [ ! -f "gradle/wrapper/gradle-wrapper.jar" ]; then
  mkdir -p gradle/wrapper
  curl -fsSL "https://raw.githubusercontent.com/gradle/gradle/v8.11.1/gradle/wrapper/gradle-wrapper.jar" -o gradle/wrapper/gradle-wrapper.jar
fi

chmod +x gradlew
./gradlew :neoforge:build --build-cache
./gradlew :fabric:build --build-cache

mkdir -p dist-curseforge
rm -f dist-curseforge/ingen_genes-*.jar
cp neoforge/build/libs/ingen_genes-neoforge-2.0.64.jar dist-curseforge/
cp fabric/build/libs/ingen_genes-fabric-2.0.64.jar dist-curseforge/

echo "Artifacts ready in dist-curseforge/:"
ls -lh dist-curseforge/
