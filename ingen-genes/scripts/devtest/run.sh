#!/usr/bin/env bash
# Puts the test in place, runs it, prints the DEVTEST lines and always takes it out again.
set -u; cd "$(dirname "$0")/../.."
export JAVA_HOME="C:\\Program Files\\Eclipse Adoptium\\jdk-21.0.9.10-hotspot"
J=neoforge/src/main/java/com/ingen/ingengenes/neoforge/devtest; S=neoforge/src/main/resources/data/ingen_genes/structure
cp neoforge/build.gradle neoforge/build.gradle.keep
trap 'mv -f neoforge/build.gradle.keep neoforge/build.gradle; rm -rf "$J" "$S" neoforge/run-gametest' EXIT
mkdir -p "$J" "$S"; cp scripts/devtest/DevTest.java.txt "$J/DevTest.java"; cp scripts/devtest/devtest.nbt "$S/"
printf "\nloom { runs { gameTest { server(); property 'neoforge.gameTestServer','true'; property 'neoforge.enabledGameTestNamespaces','ingen_genes'; runDir 'run-gametest' } } }\n" >> neoforge/build.gradle
LOG="${TMPDIR:-${TEMP:-/tmp}}/devtest.log"
timeout 570 ./gradlew.bat :neoforge:runGameTest --offline > "$LOG" 2>&1
grep -a "DEVTEST\|error:\|FAILED\|went wrong\|Exception" "$LOG" | cut -c1-220
