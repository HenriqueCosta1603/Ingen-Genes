#!/usr/bin/env bash
# Full delivery of one version. Write the CHANGELOG entry first, then:
#   bash scripts/release.sh 2.0.34 "Triceratops novo" [image.png ...]
# bumps the version files, builds NeoForge then Fabric here and in OneDrive, puts the JARs in Documents\InGen and in
# both dist-curseforge folders, writes entrega-X, backs the code up on GitHub and keeps a light zip of it.
set -euo pipefail
NEW="$1"; DESC="$2"; shift 2
SRC="$(cd "$(dirname "$0")/.." && pwd)"; cd "$SRC"
OLD="$(sed -n 's/^mod_version=//p' gradle.properties | tr -d '\r ')"
DOCS="/c/Users/henri/OneDrive/Documentos/InGen"
OD="$DOCS/ingen-genes-2_0_10-architectury/ingen-genes-2.0.10"
export JAVA_HOME="C:\\Program Files\\Eclipse Adoptium\\jdk-21.0.9.10-hotspot"
grep -q "^## \[$NEW\]" CHANGELOG.md || { echo "CHANGELOG has no [$NEW] entry"; exit 1; }
if [ "$OLD" != "$NEW" ]; then
  for f in build-mod.sh CURSEFORGE_README.md dev.bat fabric/src/main/resources/fabric.mod.json gradle.properties \
      neoforge/src/main/resources/META-INF/neoforge.mods.toml common/src/main/java/com/ingen/ingengenes/InGenGenes.java; do
    grep -qF "$OLD" "$f" || { echo "$f does not name $OLD"; exit 1; }
    sed -i "s/${OLD//./\\.}/$NEW/g" "$f"
  done
fi
build() { for l in neoforge fabric; do ./gradlew.bat ":$l:build" "$@" --offline -q > "$SRC/build-$l-$NEW.log" 2>&1 \
  || { echo "BUILD FAILED $l (build-$l-$NEW.log)"; exit 1; }; echo "built $l in $PWD"; done; }
place() { mkdir -p "$1" "$2"; find "$1" -maxdepth 1 -name 'ingen_genes-*.jar' ! -name "*-$NEW.jar" -exec mv -f {} "$2/" \;
  cp "$SRC/neoforge/build/libs/ingen_genes-neoforge-$NEW.jar" "$SRC/fabric/build/libs/ingen_genes-fabric-$NEW.jar" "$1/"; }
build
place dist-curseforge dist-curseforge/old; cp dev.bat dist-curseforge/
rc=0; MSYS_NO_PATHCONV=1 robocopy "$(cygpath -w "$SRC")" "$(cygpath -w "$OD")" /MIR /XD .gradle build dist-curseforge .idea run \
  /XF '*.log' 'build_log*.txt' /NFL /NDL /NJH /NJS /R:2 /W:2 > /dev/null || rc=$?
[ "$rc" -lt 8 ] || { echo "robocopy failed rc=$rc"; exit 1; }
place "$OD/dist-curseforge" "$OD/dist-curseforge/old"; cp dev.bat "$OD/dist-curseforge/"
place "$DOCS" "$OD/dist-curseforge/old"
( cd "$OD" && build -I gradle/ingen-build-dir.gradle )
OUT="$SRC/../entrega-$NEW"; mkdir -p "$OUT"; cp dist-curseforge/*-"$NEW".jar dev.bat CHANGELOG.md "$@" "$OUT/"
bash scripts/backup-github.sh "$DESC" 2>&1 | grep -v 'LF will be\|CRLF will' || true
git -C "$SRC/../_github-Ingen-Genes" archive --format=zip -o "$(cygpath -m "$DOCS")/backups/ingen-genes-$NEW-codigo.zip" "v$NEW"
echo "== $NEW"; ls "$DOCS"/*.jar "$OD"/dist-curseforge/*.jar "$OUT"; git -C "$SRC/../_github-Ingen-Genes" ls-remote origin "v$NEW"
