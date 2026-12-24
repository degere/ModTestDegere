@echo off
setlocal
rem Compila el engine Modded Exes (xray-monolith) con el parche Roguelike.
rem Las rutas son relativas al script; solo VCVARS puede fijarse (odefinirse como variable de entorno).
set "ROOT=%~dp0.."
set "ENGINE=%ROOT%\extern\xray-monolith"
if not defined VCVARS set "VCVARS=C:\Program Files\Microsoft Visual Studio\18\Insiders\VC\Auxiliary\Build\vcvars64.bat"
if not exist "%VCVARS%" (
    echo ERROR: no se encontro vcvars64.bat (define la variable VCVARS con su ruta)
    exit /b 1
)
call "%VCVARS%" >nul
cd /d "%ENGINE%\src"
MSBuild.exe engine-vs2026.sln -p:Configuration=DX11 -p:Platform=x64 -p:PlatformToolset=v145 -p:PreBuildEventUseInBuild=false -m -nologo -v:m > "%ROOT%\tools\build_monolith.log" 2>&1
set "RC=%ERRORLEVEL%"
echo BUILD_EXIT=%RC%
exit /b %RC%
