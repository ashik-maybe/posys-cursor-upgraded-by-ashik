#!/bin/sh
# Posy's Cursor installer — X11 + Wayland.
# Usage:
#   ./install.sh [theme-dir-name] [--size N]
#   ./install.sh --extra <role>/<variant> [--theme <installed-theme-dir>]
set -eu

THEME=""
SIZE="32"
EXTRA=""
THEME_OVERRIDE=""

while [ $# -gt 0 ]; do
	case "$1" in
	--size)
		SIZE="$2"
		shift 2
		;;
	--size=*)
		SIZE="${1#--size=}"
		shift
		;;
	--extra)
		EXTRA="$2"
		shift 2
		;;
	--extra=*)
		EXTRA="${1#--extra=}"
		shift
		;;
	--theme)
		THEME_OVERRIDE="$2"
		shift 2
		;;
	--theme=*)
		THEME_OVERRIDE="${1#--theme=}"
		shift
		;;
	-h | --help)
		echo "Usage: install.sh [theme-dir-name] [--size N]"
		echo "       install.sh --extra <role>/<variant> [--theme <theme-dir>]"
		exit 0
		;;
	-*)
		echo "unknown option: $1" >&2
		exit 2
		;;
	*)
		THEME="$1"
		shift
		;;
	esac
done

SCRIPT_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
ICON_DIR="$HOME/.icons"
XDG_ICON_DIR="$HOME/.local/share/icons"

set_xresources() {
	# Replace (never duplicate) Xcursor lines in ~/.Xresources.
	touch ~/.Xresources
	tmp=$(mktemp)
	grep -v '^Xcursor\.\(theme\|size\)' ~/.Xresources >"$tmp" || true
	printf 'Xcursor.theme: %s\nXcursor.size: %s\n' "$1" "$2" >>"$tmp"
	mv "$tmp" ~/.Xresources
	if command -v xrdb >/dev/null 2>&1; then
		xrdb -merge ~/.Xresources 2>/dev/null || true
	fi
}

install_theme() {
	theme_dir="$1"
	name=$(basename "$theme_dir")
	mkdir -p "$ICON_DIR" "$XDG_ICON_DIR"
	case "$name" in
	    ""|.|..|/*|*/*) echo "invalid theme name: $name" >&2; exit 1 ;;
	esac
	rm -rf "${ICON_DIR:?}/$name" "${XDG_ICON_DIR:?}/$name"
	cp -r "$theme_dir" "$ICON_DIR/$name"
	cp -r "$theme_dir" "$XDG_ICON_DIR/$name"

	# GNOME / GTK
	if command -v gsettings >/dev/null 2>&1; then
		gsettings set org.gnome.desktop.interface cursor-theme "$name" 2>/dev/null || true
		gsettings set org.gnome.desktop.interface cursor-size "$SIZE" 2>/dev/null || true
	fi
	# KDE Plasma 5/6
	if command -v kwriteconfig5 >/dev/null 2>&1; then
		kwriteconfig5 --file kcminputrc --group Mouse --key cursorTheme "$name" 2>/dev/null || true
		kwriteconfig5 --file kcminputrc --group Mouse --key cursorSize "$SIZE" 2>/dev/null || true
	elif command -v kwriteconfig6 >/dev/null 2>&1; then
		kwriteconfig6 --file kcminputrc --group Mouse --key cursorTheme "$name" 2>/dev/null || true
		kwriteconfig6 --file kcminputrc --group Mouse --key cursorSize "$SIZE" 2>/dev/null || true
	fi
	# XWayland / X11 fallback via a default inheritance shim
	mkdir -p "$ICON_DIR/default"
	printf '[Icon Theme]\nInherits=%s\n' "$name" >"$ICON_DIR/default/index.theme"
	set_xresources "$name" "$SIZE"
	# Flatpak
	if command -v flatpak >/dev/null 2>&1; then
		flatpak override --user --filesystem=~/.icons:ro 2>/dev/null || true
		flatpak override --user --env=XCURSOR_THEME="$name" --env=XCURSOR_SIZE="$SIZE" 2>/dev/null || true
	fi
	echo "Installed '$name' (size $SIZE)."
	echo "For a full effect in every session, also export:"
	echo "  export XCURSOR_THEME=$name"
	echo "  export XCURSOR_SIZE=$SIZE"
}

install_extra() {
	# EXTRA = <role>/<variant>; files live at extras/<role>/<variant>/<canonical>+aliases
	src="$SCRIPT_DIR/extras/$EXTRA"
	if [ ! -d "$src" ]; then
		echo "extra not found: $src" >&2
		exit 1
	fi
	theme_name="$THEME_OVERRIDE"
	if [ -z "$theme_name" ]; then
		# default: the most recently installed posy theme in ~/.icons, else 'default'
		theme_name=$(find "$ICON_DIR" -maxdepth 1 -name 'posy-*' -printf '%T@ %f\n' 2>/dev/null | sort -nr | head -n1 | cut -d' ' -f2- || true)
		[ -z "$theme_name" ] && theme_name="$THEME"
		[ -z "$theme_name" ] && theme_name="default"
	fi
	dest="$ICON_DIR/$theme_name/cursors"
	dest_xdg="$XDG_ICON_DIR/$theme_name/cursors"
	if [ ! -d "$dest" ]; then
		echo "theme '$theme_name' not installed in $ICON_DIR — install a theme first" >&2
		exit 1
	fi
	for f in "$src"/*; do
		cp "$f" "$dest/"
		[ -d "$dest_xdg" ] && cp "$f" "$dest_xdg/"
	done
	echo "Installed extra '$EXTRA' into theme '$theme_name'."
}

if [ -n "$EXTRA" ]; then
	install_extra
	exit 0
fi

if [ -z "$THEME" ]; then
	# If exactly one theme dir sits next to this script, use it (per-theme archives).
	found=""
	count=0
	for d in "$SCRIPT_DIR"/posy-*; do
		[ -d "$d" ] && {
			found="$d"
			count=$((count + 1))
		}
	done
	if [ "$count" -eq 1 ]; then
		THEME="$found"
	elif [ "$count" -gt 1 ]; then
		echo "multiple themes found; specify one:" >&2
		for d in "$SCRIPT_DIR"/posy-*; do [ -d "$d" ] && echo "  $(basename "$d")"; done >&2
		exit 2
	else
		echo "usage: install.sh <theme-dir-name> [--size N]" >&2
		echo "available themes:" >&2
		ls "$SCRIPT_DIR" >&2 2>/dev/null || true
		exit 2
	fi
fi

case "$THEME" in
/*) theme_path="$THEME" ;;
*) theme_path="$SCRIPT_DIR/$THEME" ;;
esac
if [ ! -d "$theme_path/cursors" ]; then
	echo "theme not found: $theme_path" >&2
	exit 1
fi
install_theme "$theme_path"
