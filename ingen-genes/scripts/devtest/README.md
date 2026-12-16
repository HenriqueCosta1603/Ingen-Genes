# In-game behaviour test (NeoForge GameTest server, no client, no EULA)
1. Copy `DevTest.java.txt` to `neoforge/src/main/java/com/ingen/ingengenes/neoforge/devtest/DevTest.java` and
   `devtest.nbt` to `neoforge/src/main/resources/data/ingen_genes/structure/`.
2. Add to `neoforge/build.gradle`:
   `loom { runs { gameTest { server(); property 'neoforge.gameTestServer','true'; property 'neoforge.enabledGameTestNamespaces','ingen_genes'; runDir 'run-gametest' } } }`
3. Delete `neoforge/run-gametest/world` (old animals stay in it) and run `gradlew :neoforge:runGameTest --offline`; read the `DEVTEST` lines.
4. Remove all of it before a release.
