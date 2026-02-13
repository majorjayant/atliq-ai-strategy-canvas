#!/bin/bash
# Quick Canvas Generator - Interactive Mode

echo "🎨 Strategy Canvas Generator"
echo "============================"
echo ""
echo "Paste your questionnaire below, then press Ctrl+D:"
echo ""

cd /app/backend
python3 generate_canvas.py --interactive
