@echo off
setlocal
set "ROOT=%~dp0.."
set "BIF32=C:\PIPELINE_local\ThirdParty\Maya\Bifrost\Maya2027\3.2.0.8"
if not exist "%BIF32%\bifrost.mod" set "BIF32=E:\PIPELINE\ThirdParty\Maya\Bifrost\Maya2027\3.2.0.8"

if exist "%BIF32%\bifrost.mod" (
    if defined MAYA_MODULE_PATH (
        set "MAYA_MODULE_PATH=%BIF32%;%MAYA_MODULE_PATH%"
    ) else (
        set "MAYA_MODULE_PATH=%BIF32%"
    )
    echo Using Bifrost 3.2.0.8 module from: %BIF32%
) else (
    echo WARNING: Bifrost 3.2.0.8 not found at %BIF32%, using default system Bifrost.
)

set "NEDO_CFG=%ROOT%\pack\nedo_pack_config.json"
if defined BIFROST_LIB_CONFIG_FILES (
    set "BIFROST_LIB_CONFIG_FILES=%NEDO_CFG%;%BIFROST_LIB_CONFIG_FILES%"
) else (
    set "BIFROST_LIB_CONFIG_FILES=%NEDO_CFG%"
)

set "MAYA_EXE=C:\Program Files\Autodesk\Maya2027\bin\maya.exe"
echo Launching Maya 2027 with NeDO Bifrost Pack...
start "" "%MAYA_EXE%" %*
endlocal
