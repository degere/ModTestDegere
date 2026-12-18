@echo off
REM build_engine.cmd — compila proyectos del motor xray-16 (submódulo)
REM Uso:  tools\build_engine.cmd [proyecto] [config] [plataforma]
REM Ej.:  tools\build_engine.cmd xrCore Release x64
REM       tools\build_engine.cmd engine.sln Release x64   (solución completa)

setlocal
set "REPO=%~dp0.."
set "ENGINE=%REPO%\extern\xray-16"
set "PROJECT=%~1"
set "CONFIG=%~2"
set "PLATFORM=%~3"

if "%PROJECT%"==""  set "PROJECT=xrCore"
if "%CONFIG%"==""   set "CONFIG=Release"
if "%PLATFORM%"=="" set "PLATFORM=x64"

set "VCVARS=C:\Program Files\Microsoft Visual Studio\18\Insiders\VC\Auxiliary\Build\vcvars64.bat"
if not exist "%VCVARS%" (
    echo ERROR: no se encontro vcvars64.bat. Ajusta VCVARS en este script.
    exit /b 1
)

REM Restaurar paquetes NuGet del motor (packages.config)
if not exist "%ENGINE%\src\packages" (
    echo Restaurando paquetes NuGet del motor...
    where nuget >nul 2>nul || set "PATH=%USERPROFILE%\bin;%PATH%"
    pushd "%ENGINE%\src"
    nuget restore engine.sln -PackagesDirectory packages -NonInteractive
    popd
)

call "%VCVARS%" >nul

REM Notas:
REM  - PlatformToolset=v145: VS 18 Insiders; el motor declara v143 (VS 2022).
REM  - PreBuildEventUseInBuild=false: evita el bug de "call .GitInfo.cmd"
REM    (cmd no resuelve nombres de fichero que empiezan por punto).
pushd "%ENGINE%\src"
if /i "%PROJECT%"=="engine.sln" (
    MSBuild.exe engine.sln -p:Configuration=%CONFIG% -p:Platform=%PLATFORM% -p:PlatformToolset=v145 -p:PreBuildEventUseInBuild=false -m -nologo -v:m
) else (
    MSBuild.exe "%PROJECT%\%PROJECT%.vcxproj" -p:Configuration=%CONFIG% -p:Platform=%PLATFORM% -p:PlatformToolset=v145 -p:PreBuildEventUseInBuild=false -p:SolutionDir="%ENGINE%\src\\" -m -nologo -v:m
)
popd
endlocal
