#!/bin/sh
set -eu

if [ "$(uname -s)" != "Darwin" ]; then
    echo "Karabiner-Elements is available only for macOS. Nothing was changed." >&2
    exit 1
fi

config_dir=${KARABINER_CONFIG_DIR:-"$HOME/.config/karabiner/assets/complex_modifications"}
destination="$config_dir/hyperkey.json"
mkdir -p "$config_dir"

temporary=$(/usr/bin/mktemp "${TMPDIR:-/tmp}/hyperkey.XXXXXX")
trap 'rm -f "$temporary"' EXIT HUP INT TERM

cat >"$temporary" <<'JSON'
{
    "title": "Hyperkey setup (Caps Lock -> Hyper / Cmd+Tab, Right Shift -> Raycast)",
    "rules": [
        {
            "description": "Caps Lock -> Hyper (held + key) / Cmd+Tab (tap)",
            "manipulators": [{
                "type": "basic",
                "from": { "key_code": "caps_lock", "modifiers": { "optional": ["any"] } },
                "parameters": {
                    "basic.to_if_alone_timeout_milliseconds": 200,
                    "basic.to_if_held_down_threshold_milliseconds": 150
                },
                "to": [{ "key_code": "left_shift", "lazy": true,
                         "modifiers": ["left_command", "left_control", "left_option"] }],
                "to_if_alone": [{ "key_code": "tab", "modifiers": ["left_command"] }]
            }]
        },
        {
            "description": "Right Shift -> Cmd+Space (tap) / normal shift (held)",
            "manipulators": [{
                "type": "basic",
                "from": { "key_code": "right_shift", "modifiers": { "optional": ["any"] } },
                "parameters": {
                    "basic.to_if_alone_timeout_milliseconds": 150,
                    "basic.to_if_held_down_threshold_milliseconds": 150
                },
                "to": [{ "key_code": "right_shift", "lazy": true }],
                "to_if_alone": [{ "key_code": "spacebar", "modifiers": ["left_command"] }]
            }]
        }
    ]
}
JSON

if [ -e "$destination" ] && ! cmp -s "$temporary" "$destination"; then
    backup="$destination.backup.$(date +%Y%m%d%H%M%S)"
    cp -p "$destination" "$backup"
    echo "Backed up the previous configuration to $backup"
fi

chmod 644 "$temporary"
mv "$temporary" "$destination"
trap - EXIT HUP INT TERM

echo "Installed the Hyperkey configuration at $destination"
if [ ! -d "/Applications/Karabiner-Elements.app" ]; then
    echo "Karabiner-Elements is not installed. Install it before you enable the rules."
fi
echo "Enable both rules in Karabiner-Elements > Complex Modifications."
