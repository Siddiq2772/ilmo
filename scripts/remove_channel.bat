@echo off
cd /d "%~dp0.."
node scripts\remove_channel.js %*
if "%~1"=="" pause

