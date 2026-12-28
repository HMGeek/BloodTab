@echo off
setlocal
if not exist build mkdir build
if not exist build\json.hpp curl.exe -fsSL --max-time 40 https://raw.githubusercontent.com/nlohmann/json/v3.12.0/single_include/nlohmann/json.hpp -o build\json.hpp
certutil -hashfile build\json.hpp SHA256 | findstr /i aaf127c04cb31c406e5b04a63f1ae89369fccde6d8fa7cdda1ed4f32dfc5de63 >nul || exit /b 1
for %%i in (c h) do if not exist build\yyjson.%%i curl.exe -fsSL --max-time 40 https://raw.githubusercontent.com/ibireme/yyjson/0.12.0/src/yyjson.%%i -o build\yyjson.%%i
certutil -hashfile build\yyjson.c SHA256 | findstr /i ac2e9bbb2e2d9149d90878d40506a1d624fa0b33c979a11b61075c54782c6d6a >nul || exit /b 1
certutil -hashfile build\yyjson.h SHA256 | findstr /i 175867c5493a5df648cec566717fa1c29aa2f6096f5f0cf1efad0b65e1f6d7b3 >nul || exit /b 1
if not defined VSCMD_VER call "%ProgramFiles(x86)%\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
cl /nologo /O2 /MT /DYYJSON_DISABLE_WRITER=1 /c build\yyjson.c /Fobuild\yyjson.obj || exit /b 1
cl /nologo /Ibuild /utf-8 /O2 /MT /EHsc /std:c++17 /D_CRT_SECURE_NO_WARNINGS /c bridge.cpp /Fobuild\bridge.obj || exit /b 1
lib /nologo /out:build\bridge.lib build\bridge.obj build\yyjson.obj || exit /b 1
if not defined BT_OUTPUT set BT_OUTPUT=build/bloodtab.exe
blood build bloodtab.main -o "%BT_OUTPUT%"
