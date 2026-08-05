#!/bin/sh
set -eu

install_dir=${INSTALL_DIR:-"$HOME/.local/bin"}
destination="$install_dir/xattremove"
source_url=${XATTREMOVE_SOURCE_URL:-"https://raw.githubusercontent.com/luisKisters/luis-dotfiles-and-scripts/main/bin/xattremove"}

if ! command -v python3 >/dev/null 2>&1; then
    echo "xattremove requires Python 3." >&2
    exit 1
fi

mkdir -p "$install_dir"
temporary=$(/usr/bin/mktemp "${TMPDIR:-/tmp}/xattremove.XXXXXX")
trap 'rm -f "$temporary"' EXIT HUP INT TERM

if [ -n "${XATTREMOVE_SOURCE_FILE:-}" ]; then
    cp "$XATTREMOVE_SOURCE_FILE" "$temporary"
else
    if ! command -v curl >/dev/null 2>&1; then
        echo "curl is required for installation." >&2
        exit 1
    fi
    curl -fsSL "$source_url" -o "$temporary"
fi

python3 "$temporary" help >/dev/null
chmod 755 "$temporary"

if [ -e "$destination" ] && ! cmp -s "$temporary" "$destination"; then
    backup="$destination.backup.$(date +%Y%m%d%H%M%S)"
    cp -p "$destination" "$backup"
    echo "Backed up the previous command to $backup"
fi

mv "$temporary" "$destination"
trap - EXIT HUP INT TERM

echo "Installed xattremove in $install_dir"
case ":$PATH:" in
    *":$install_dir:"*) ;;
    *) echo "Add $install_dir to PATH to use xattremove directly." ;;
esac
