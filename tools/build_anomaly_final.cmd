@echo off
setlocal
set "VCVARS=C:\Program Files\Microsoft Visual Studio\18\Insiders\VC\Auxiliary\Build\vcvars64.bat"
if not exist "%VCVARS%" (
    echo ERROR: no se encontro vcvars64.bat
    exit /b 1
)
call "%VCVARS%" >nul
cd /d "C:\GITHUB\Mod-Roguelike-stalker\ModTestDegere\extern\xray-anomaly\src"
MSBuild.exe engine-vs2026.sln -p:Configuration=DX11 -p:Platform=x64 -p:PlatformToolset=v145 -p:PreBuildEventUseInBuild=false -m -nologo -v:m > "C:\GITHUB\Mod-Roguelike-stalker\ModTestDegere\tools\build_anomaly_final.log" 2>&1
set "RC=%ERRORLEVEL%"
cd /d "C:\GITHUB\Mod-Roguelike-stalker"
echo BUILD_EXIT=%RC%
exit /b %RC%
