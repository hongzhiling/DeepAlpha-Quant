#!/bin/bash
echo "==================================================="
echo "     DeepAlpha-Quant Intelligent Trading System"
echo "==================================================="
echo ""
echo "[1] Start Trading (Paper Mode)"
echo "[2] Start Dashboard"
echo "[3] System Diagnosis"
echo "[4] Generate Demo Data"
echo ""
read -p "Please select (1-4): " choice

case $choice in
    1) python3 manage.py run --mode PAPER ;;
    2) python3 manage.py dashboard ;;
    3) python3 manage.py doctor ;;
    4) python3 manage.py gen-data ;;
    *) echo "Invalid option" ;;
esac