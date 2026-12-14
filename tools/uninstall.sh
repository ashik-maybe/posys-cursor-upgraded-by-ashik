#!/bin/sh
# Posy's Cursor uninstaller — X11 + Wayland.
# Usage:
#   ./uninstall.sh                      interactive (terminal only)
#   ./uninstall.sh --theme <name>       remove one installed posy-* theme
#   ./uninstall.sh --all                remove every installed posy-* theme
# Only ever touches posy-* directories under ~/.icons and
# ~/.local/share/icons. Never guesses: interactive mode asks first.
set -eu

MODE=""
THEME_NAME=""

while [ $# -gt 0 ]; do
	case "$1" in
	--all)
		MODE="all"
		shift
		;;
	--theme)
		MODE="one"
		THEME_NAME="$2"
		shift 2
		;;
	--theme=*)
		MODE="one"
		THEME_NAME="${1#--theme=}"
		shift
		;;
	-h | --help)
		echo "Usage: uninstall.sh [--theme <name> | --all]"
		exit 0
		;;
	-*)
		echo "unknown option: $1" >&2
		exit 2
		;;
	*)
		echo "unexpected argument: $1" >&2
		exit 2
		;;
	esac
done

ICON_DIR="$HOME/.icons"
XDG_ICON_DIR="$HOME/.local/share/icons"

installed_themes() {
	# Print installed posy-* theme dir names (unique, from both icon dirs).
	for base in "$ICON_DIR" "$XDG_ICON_DIR"; do
		[ -d "$base" ] || continue
		for d in "$base"/posy-*; do
			[ -d "$d" ] && basename "$d"
		done
	done | sort -u
}

confirm() {
	printf "Remove %s? [y/N]: " "$1"
	read -r ans || return 1
	case "$ans" in
	y | Y | yes | Yes) return 0 ;;
	*) return 1 ;;
	esac
}

reset_desktop_if_needed() {
	# If the removed theme was the active one, fall back to Adwaita and
	# strip our Xcursor lines from ~/.Xresources.
	removed="$1"
	active=""
	if [ -f ~/.Xresources ]; then
		active=$(sed -n 's/^Xcursor\.theme:[[:space:]]*//p' ~/.Xresources | tail -n1)
	fi
	if [ "$active" = "$removed" ]; then
		tmp=$(mktemp)
		grep -v '^Xcursor\.\(theme\|size\)' ~/.Xresources >"$tmp" || true
		mv "$tmp" ~/.Xresources
		if command -v gsettings >/dev/null 2>&1; then
			gsettings set org.gnome.desktop.interface cursor-theme "Adwaita" 2>/dev/null || true
			gsettings set org.gnome.desktop.interface cursor-size 24 2>/dev/null || true
		fi
		if command -v kwriteconfig5 >/dev/null 2>&1; then
			kwriteconfig5 --file kcminputrc --group Mouse --key cursorTheme "Adwaita" 2>/dev/null || true
		elif command -v kwriteconfig6 >/dev/null 2>&1; then
			kwriteconfig6 --file kcminputrc --group Mouse --key cursorTheme "Adwaita" 2>/dev/null || true
		fi
		echo "Reset cursor theme to Adwaita."
	fi
	# Remove our default-inheritance shim if it pointed at the removed theme.
	shim="$ICON_DIR/default/index.theme"
	if [ -f "$shim" ] && grep -q "Inherits=$removed" "$shim"; then
		rm -f "$shim"
	fi
}

remove_theme() {
	name="$1"
	case "$name" in
	posy-*)
		rm -rf "${ICON_DIR:?}/$name" "${XDG_ICON_DIR:?}/$name"
		reset_desktop_if_needed "$name"
		echo "Removed '$name'."
		;;
	*)
		echo "refusing to remove non-posy theme: $name" >&2
		exit 1
		;;
	esac
}

if [ -z "$MODE" ]; then
	if [ ! -t 0 ]; then
		echo "usage: uninstall.sh [--theme <name> | --all]" >&2
		exit 2
	fi
	themes=$(installed_themes)
	if [ -z "$themes" ]; then
		echo "No posy-* themes installed."
		exit 0
	fi
	echo "Installed Posy themes:"
	n=0
	for t in $themes; do
		n=$((n + 1))
		echo "  $n) $t"
	done
	printf "Remove which? (number, 'all', or Enter to cancel): "
	read -r pick || exit 1
	case "$pick" in
	"")
		echo "Nothing removed."
		exit 0
		;;
	all)
		for t in $themes; do
			confirm "$t" && remove_theme "$t"
		done
		;;
	*[!0-9]*)
		echo "invalid choice: $pick" >&2
		exit 2
		;;
	*)
		[ "$pick" -ge 1 ] && [ "$pick" -le "$n" ] || {
			echo "out of range" >&2
			exit 2
		}
		# shellcheck disable=SC2086
		set -- $themes
		eval "THEME_NAME=\${$pick}"
		confirm "$THEME_NAME" && remove_theme "$THEME_NAME"
		;;
	esac
	exit 0
fi

if [ "$MODE" = "all" ]; then
	for t in $(installed_themes); do
		remove_theme "$t"
	done
else
	case "$THEME_NAME" in
	posy-*) remove_theme "$THEME_NAME" ;;
	*)
		echo "theme name must start with posy-: $THEME_NAME" >&2
		exit 2
		;;
	esac
fi
