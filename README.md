<p align="center"><img src="assets/icon.svg" width="96" height="96" alt="dotfiles and scripts icon"></p>

# Luis dotfiles and scripts

Small, auditable tools for macOS and Linux.

## Install `xattremove`

`xattremove` lists, explains, removes, and verifies extended file attributes. It does not delete file contents. It uses Python 3 and works on macOS and Linux.

```sh
curl -fsSL https://raw.githubusercontent.com/luisKisters/luis-dotfiles-and-scripts/main/install-xattremove.sh | sh
```

Usage:

```sh
xattremove list ./
xattremove filename.dmg
xattremove ./
```

macOS can keep system-protected attributes such as `com.apple.macl` and `com.apple.provenance`. The command reports them and returns status 1. `sudo` does not bypass System Integrity Protection.

## Install `cla` and `coa`

`cla` starts Claude Code in automatic permission mode. `coa` starts Codex without approval prompts while it keeps the `workspace-write` sandbox.

```sh
curl -fsSL https://raw.githubusercontent.com/luisKisters/luis-dotfiles-and-scripts/main/install-cla-coa.sh | sh
```

The installer does not install Claude Code or Codex.

## Install the Karabiner Hyperkey configuration

Karabiner-Elements is available only for macOS. This installer contains the complete configuration and does not fetch another configuration file.

```sh
curl -fsSL https://raw.githubusercontent.com/luisKisters/luis-dotfiles-and-scripts/main/install-karabiner-hyperkey.sh | sh
```

The installer adds these predefined rules:

- Hold Caps Lock: Hyper key.
- Tap Caps Lock: Cmd+Tab.
- Hold right Shift: normal right Shift.
- Tap right Shift: Cmd+Space.

After installation, open Karabiner-Elements and enable both rules under **Complex Modifications**.

## Custom install directories

Set `INSTALL_DIR` for command installers:

```sh
curl -fsSL https://raw.githubusercontent.com/luisKisters/luis-dotfiles-and-scripts/main/install-xattremove.sh | INSTALL_DIR="$HOME/bin" sh
```
