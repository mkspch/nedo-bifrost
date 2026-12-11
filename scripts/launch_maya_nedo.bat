@echo off
setlocal
set "ROOT=%~dp0.."
set "NEDO_CFG=%ROOT%\pack\nedo_pack_config.json"
if defined BIFROST_LIB_CONFIG_FILES (
    set "BIFROST_LIB_CONFIG_FILES=%NEDO_CFG%;%BIFROST_LIB_CONFIG_FILES%"
) else (
    set "BIFROST_LIB_CONFIG_FILES=%NEDO_CFG%"
)
set "MAYA_EXE=C:\Program Files\Autodesk\Maya2027\bin\maya.exe"
if not exist "%MAYA_EXE%" set "MAYA_EXE=C:\Program Files\Autodesk\Maya2026\bin\maya.exe"
echo Launching Maya with NeDO Bifrost Pack: %BIFROST_LIB_CONFIG_FILES%
start "" "%MAYA_EXE%" %*
endlocal
