@echo off
if /i "%~1"=="--inside" goto :start
cmd /k ""%~f0" --inside"
exit /b

:start
setlocal enabledelayedexpansion
cd /d "%~dp0"
:: rodando de dentro de dist-curseforge (ou outra subpasta): sobe para a pasta do projeto
if not exist "gradle.properties" if exist "..\gradle.properties" cd /d "%~dp0.."
set "MOD_VERSION="
for /f "tokens=2 delims==" %%V in ('findstr /b /c:"mod_version=" gradle.properties') do set "MOD_VERSION=%%V"
if not defined MOD_VERSION set "MOD_VERSION=2.0.75"
if not defined INGEN_BUILD_DIR set "INGEN_BUILD_DIR=%USERPROFILE%\.ingen-build"
title InGen Genes v%MOD_VERSION% - Build Java 21

echo ========================================================
echo   InGen Genes v%MOD_VERSION% - Architectury Build MC 1.21.1
echo   Pasta do projeto: %CD%
echo   Saida do build:   %INGEN_BUILD_DIR%
echo   Se o SmartScreen bloquear: Unblock-File dev.bat
echo ========================================================
echo.
echo "%CD%" | findstr /i "OneDrive" >nul
if not errorlevel 1 (
    echo [AVISO] O projeto esta dentro do OneDrive. Funciona, mas o OneDrive pode
    echo         desfazer ou travar arquivos. Recomendado: C:\Users\%USERNAME%\InGen
    echo.
)

:: 1. Achar o Java 21 (JAVA_HOME, Eclipse Adoptium, Microsoft, Zulu ou o java do PATH)
set "JDK21="
if defined JAVA_HOME if exist "%JAVA_HOME%\bin\java.exe" (
    "%JAVA_HOME%\bin\java.exe" -version 2>&1 | findstr /c:"version \"21" >nul && set "JDK21=%JAVA_HOME%"
)
if not defined JDK21 for /d %%J in ("C:\Program Files\Eclipse Adoptium\jdk-21*" "C:\Program Files\Microsoft\jdk-21*" "C:\Program Files\Zulu\zulu-21*" "C:\Program Files\Java\jdk-21*") do (
    if not defined JDK21 if exist "%%~J\bin\java.exe" set "JDK21=%%~J"
)
if defined JDK21 (
    set "JAVA_HOME=!JDK21!"
    set "PATH=!JDK21!\bin;!PATH!"
    echo [Java] Usando Java 21 em !JDK21!
) else (
    java -version 2>&1 | findstr /c:"version \"21" >nul
    if errorlevel 1 goto :no_java
    echo [Java] Usando o Java 21 do PATH
)

echo [1/4] Texturas e modelos ja estao versionados em src/main/resources. Pulando geracao Python.
echo        (Dinos: py -3 scripts\pipeline\build_geo.py  -- gera .geo.json, animacoes, .bbmodel e texturas; requer Pillow e numpy)
echo        GeckoLib 4.6.6 e obrigatorio: coloque o jar do GeckoLib na pasta mods junto com o InGen Genes.

set "GRADLE_ARGS=-I gradle\ingen-build-dir.gradle --build-cache"

:check_gradle
set "GRADLE_RUN="
if exist "gradle\wrapper\gradle-wrapper.jar" set "GRADLE_RUN=%CD%\gradlew.bat"
if defined GRADLE_RUN goto :build_neoforge

echo [Setup] Baixando gradle-wrapper.jar 8.11.1 via PowerShell...
if not exist "gradle\wrapper" mkdir "gradle\wrapper"
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://raw.githubusercontent.com/gradle/gradle/v8.11.1/gradle/wrapper/gradle-wrapper.jar' -OutFile 'gradle\wrapper\gradle-wrapper.jar' -UseBasicParsing"
if exist "gradle\wrapper\gradle-wrapper.jar" set "GRADLE_RUN=%CD%\gradlew.bat"
if defined GRADLE_RUN goto :build_neoforge

where gradle >nul 2>nul
if not errorlevel 1 set "GRADLE_RUN=gradle"
if not defined GRADLE_RUN goto :no_gradle

:build_neoforge
echo.
echo [2/4] Compilando NeoForge...
call "%GRADLE_RUN%" :neoforge:build %GRADLE_ARGS%
if not errorlevel 1 goto :build_fabric
echo.
echo [Retry] Falhou. Parando o daemon do Gradle e tentando de novo...
call "%GRADLE_RUN%" --stop
call "%GRADLE_RUN%" :neoforge:build %GRADLE_ARGS%
if errorlevel 1 goto :fail_neoforge


:build_fabric
echo.
echo [3/4] Compilando Fabric...
call "%GRADLE_RUN%" :fabric:build %GRADLE_ARGS%
if errorlevel 1 goto :fail_fabric

echo.
echo [4/4] Copiando JARs para .minecraft\mods e dist-curseforge...
set "MODS_DIR=%APPDATA%\.minecraft\mods"
set "DIST_DIR=dist-curseforge"
if not exist "%MODS_DIR%" mkdir "%MODS_DIR%"
if not exist "%DIST_DIR%" mkdir "%DIST_DIR%"
del /q "%MODS_DIR%\ingen_genes-*.jar" 2>nul
if not exist "%DIST_DIR%\old" mkdir "%DIST_DIR%\old"
:: versoes velhas vao para dist-curseforge\old (a atual fica solta na pasta)
for %%O in ("%DIST_DIR%\ingen_genes-*.jar") do (
    echo %%~nxO | findstr /c:"-%MOD_VERSION%.jar" >nul || move /y "%%~fO" "%DIST_DIR%\old\" >nul
)

for %%F in ("%INGEN_BUILD_DIR%\neoforge\libs\ingen_genes-neoforge-%MOD_VERSION%.jar") do (
    if exist "%%F" (
        copy /y "%%F" "%MODS_DIR%\" >nul
        copy /y "%%F" "%DIST_DIR%\" >nul
        echo   + Copiado: %%~nxF
    )
)
for %%F in ("%INGEN_BUILD_DIR%\fabric\libs\ingen_genes-fabric-%MOD_VERSION%.jar") do (
    if exist "%%F" (
        copy /y "%%F" "%MODS_DIR%\" >nul
        copy /y "%%F" "%DIST_DIR%\" >nul
        echo   + Copiado: %%~nxF
    )
)

:: instancias do app CurseForge em que o mod e jogado (NeoForge): "i" e "Ingen"
set "NEO_JAR=%INGEN_BUILD_DIR%\neoforge\libs\ingen_genes-neoforge-%MOD_VERSION%.jar"
for %%I in ("i" "Ingen") do (
    if exist "%USERPROFILE%\curseforge\minecraft\Instances\%%~I\mods" if exist "%NEO_JAR%" (
        del /q "%USERPROFILE%\curseforge\minecraft\Instances\%%~I\mods\ingen_genes-*.jar" 2>nul
        copy /y "%NEO_JAR%" "%USERPROFILE%\curseforge\minecraft\Instances\%%~I\mods\" >nul
        if errorlevel 1 (
            echo   [AVISO] Nao copiou para a instancia %%~I. Feche o jogo e rode de novo.
        ) else (
            echo   + Copiado para a instancia %%~I do CurseForge
        )
    )
)
copy /y "%~f0" "%DIST_DIR%\dev.bat" >nul 2>nul
echo   + dev.bat copiado para %DIST_DIR%
echo.
echo [CONCLUIDO] Mod v%MOD_VERSION% pronto em dist-curseforge e .minecraft\mods!
goto :end

:no_java
echo [ERRO] Java 21 nao encontrado no PATH.
echo        Instale o Eclipse Temurin JDK 21: https://adoptium.net/temurin/releases/?version=21
goto :end

:no_gradle
echo [ERRO] Nao foi possivel baixar gradle-wrapper.jar nem achar o comando gradle.
echo        Verifique sua internet ou rode .github/workflows/build.yml no GitHub Actions.
goto :end

:fail_neoforge
echo [ERRO] Falha ao compilar :neoforge:build. Leia a mensagem acima.
goto :end

:fail_fabric
echo [ERRO] Falha ao compilar :fabric:build. Leia a mensagem acima.
goto :end

:end
echo.
echo Pressione qualquer tecla para fechar esta janela...
pause >nul
