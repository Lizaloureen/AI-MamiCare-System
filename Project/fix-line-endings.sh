#!/usr/bin/env bash

# Fix Windows line endings (CRLF) to Unix line endings (LF) for macOS/Linux

echo "Fixing line endings for macOS compatibility..."

# Fix the main scripts
dos2unix start-3-macos.sh 2>/dev/null || sed -i '' $'s/\r$//' start-3-macos.sh
dos2unix setup_macos.sh 2>/dev/null || sed -i '' $'s/\r$//' setup_macos.sh

# Make them executable
chmod +x start-3-macos.sh
chmod +x setup_macos.sh

echo "✓ Line endings fixed!"
echo "✓ Scripts are now executable"
echo ""
echo "You can now run:"
echo "  ./start-3-macos.sh"
echo "  ./setup_macos.sh"
