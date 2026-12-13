@echo off
cd /d "%~dp0.."
node scripts\scrape_new_videos.js %*
if "%~1"=="" pause

