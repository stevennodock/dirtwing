@echo off
rem Lance l'application SolidCraft construite depuis les sources en mode CLI.
rem DIRTWING_SOLIDCRAFT_EXE permet de pointer un autre binaire.
setlocal
if not defined DIRTWING_SOLIDCRAFT_EXE set "DIRTWING_SOLIDCRAFT_EXE=%~dp0..\..\..\rattle-craft\solidcraft\target\release\solidcraft.exe"
"%DIRTWING_SOLIDCRAFT_EXE%" --cli %*
