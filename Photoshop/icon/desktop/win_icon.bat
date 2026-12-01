@echo off
REM Regenerate Icon-win32.ico from desktop_icon-assets (kwik icon writes the
REM .ico directly; this stays for parity with the template).
set MYDIR=desktop_icon-assets
set ICON_FILE=Icon-win32.ico
convert ./%MYDIR%/icon_16x16.png ./%MYDIR%/icon_32x32.png ./%MYDIR%/icon_48x48.png %ICON_FILE%
