#!/bin/sh
# ecran virtuel puis calcul du workflow (dans le conteneur orange-tp8)
Xvfb :99 -screen 0 1600x1000x24 >/dev/null 2>&1 &
sleep 2
DISPLAY=:99 exec python -X faulthandler workflows/orange/explication_tp8.py
