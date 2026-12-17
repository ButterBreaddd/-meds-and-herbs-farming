@echo off
rem 离线构建 meds_and_herbs_farming（本机 Gradle 连不上 maven.neoforged.net，
rem 直接用缓存里的 NeoForge 21.1.265 + 合并版 Minecraft jar 编译）
setlocal

set PROJ=%~dp0..
set SRC=%PROJ%\src\main\java
set RES=%PROJ%\src\main\resources
set BUILD=%PROJ%\build
set CLASSES=%BUILD%\classes
set JAROUT=%BUILD%\libs

if not exist "%JAROUT%" mkdir "%JAROUT%"

echo [1/3] compile
if exist "%CLASSES%" rmdir /s /q "%CLASSES%"
mkdir "%CLASSES%"

javac -encoding UTF-8 -proc:none -nowarn -d "%CLASSES%" -cp "%PROJ%\classpath.txt" -sourcepath "%SRC%" "%SRC%\com\plank\meds_and_herbs\farming\*.java" "%SRC%\com\plank\meds_and_herbs\farming\block\*.java" "%SRC%\com\plank\meds_and_herbs\farming\item\*.java"
if errorlevel 1 goto :fail

echo [2/3] copy resources
xcopy /e /i /y /q "%RES%\*" "%CLASSES%\" >nul
if errorlevel 1 goto :fail

echo [3/3] jar
set JAR=%JAROUT%\meds_and_herbs_farming-1.0.0.jar
if exist "%JAR%" del "%JAR%"
jar --create --file "%JAR%" --manifest "%BUILD%\MANIFEST.MF" -C "%CLASSES%" .
if errorlevel 1 goto :fail

echo OK: %JAR%
exit /b 0

:fail
echo BUILD FAILED
exit /b 1
