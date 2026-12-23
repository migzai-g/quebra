#!/bin/sh
# cria o atalho do quebra no menu de aplicativos
DIR="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$HOME/.local/share/applications"
cat > "$HOME/.local/share/applications/quebra.desktop" <<FIM
[Desktop Entry]
Type=Application
Name=quebra
Comment=Aprenda Python errando
Exec="$DIR/.venv/bin/python" "$DIR/app.py"
Icon=utilities-terminal
Terminal=false
Categories=Education;Development;
FIM
echo "Pronto. Procure por quebra no menu."
