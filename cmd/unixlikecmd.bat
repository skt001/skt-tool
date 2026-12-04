
@echo off

:: ==========================================
:: Unix-like CMD Environment
:: Minimal Unix-style aliases for Windows CMD.
:: ==========================================

:: Add personal utilities and standard Git locations before the existing PATH.
set "PATH=%USERPROFILE%\.local\bin;%ProgramFiles%\Git\cmd;%LOCALAPPDATA%\Programs\Git\cmd;%PATH%"


:: ==========================================
:: File Operations
:: ==========================================
doskey ls=dir $*
doskey ll=dir /a /o /-c $*
doskey la=dir /a $*
doskey cat=type $*
doskey cp=copy $*
doskey mv=move $*
doskey rm=del $*


:: ==========================================
:: Search & Shell
:: ==========================================
doskey grep=findstr $*
doskey which=where $*
doskey pwd=cd
doskey clear=cls
doskey history=doskey /history
doskey aliases=doskey /macros


:: ==========================================
:: Navigation
:: ==========================================
doskey ..=cd ..
doskey ...=cd ..\..
doskey ....=cd ..\..\..
doskey home=cd /d "%USERPROFILE%"


:: ==========================================
:: Startup
:: ==========================================
title Local CMD
cd /d "%USERPROFILE%"

cmd /k
