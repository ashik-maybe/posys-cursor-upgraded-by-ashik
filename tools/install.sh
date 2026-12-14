#!/bin/sh
# Posy's Cursor installer — X11 + Wayland.
# Usage:
#   ./install.sh                              interactive (terminal only)
#   ./install.sh [theme-dir-name] [--size N]  scripted
#   ./install.sh --extra <role>/<variant> [--theme <installed-theme-dir>]
#   ./install.sh --interactive                force interactive prompts
set -eu

THEME=""
SIZE="32"
EXTRA=""
THEME_OVERRIDE=""
INTERACTIVE=0
APPLY_DE=1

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
	-i | --interactive)
		INTERACTIVE=1
		shift
		;;
	-h | --help)
		echo "Usage: install.sh [theme-dir-name] [--size N]"
		echo "       install.sh --extra <role>/<variant> [--theme <theme-dir>]"
		echo "       install.sh --interactive  (prompts for theme/size/extras)"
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

	if [ "$APPLY_DE" = 1 ]; then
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
	else
		echo "Desktop integration skipped (files only)."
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


interactive_pick() {
	# Numbered theme picker + size/DE/extras prompts. Sets THEME, SIZE,
	# APPLY_DE and (optionally) EXTRA/THEME_OVERRIDE for the flow below.
	echo "Available themes:"
	n=0
	choices=""
	for d in "$SCRIPT_DIR"/posy-*; do
		[ -d "$d/cursors" ] || continue
		n=$((n + 1))
		choices="$choices $d"
		echo "  $n) $(basename "$d")"
	done
	if [ "$n" -eq 0 ]; then
		echo "no theme directories found next to this script" >&2
		exit 1
	fi
	if [ "$n" -eq 1 ]; then
		THEME=$(basename "$choices")
		echo "Using the bundled theme: $THEME"
	else
		while :; do
			printf "Pick a theme number: "
			read -r pick || exit 1
			case "$pick" in
				''|*[!0-9]*) echo "enter a number" >&2 ;;
				*)
					[ "$pick" -ge 1 ] && [ "$pick" -le "$n" ] && break
					echo "out of range" >&2 ;;
			esac
		done
		# shellcheck disable=SC2086
		set -- $choices
		eval "THEME=\$(basename \"\${$pick}\")"
	fi
	printf "Cursor size [1080p=24, 1440p=32, 4K=48] (%s): " "$SIZE"
	if read -r ans; then
		case "$ans" in
			''|*[!0-9]*) ;;
			*) SIZE="$ans" ;;
		esac
	fi
	printf "Apply to desktop (GNOME/KDE/Flatpak/X11)? [Y/n]: "
	if read -r ans; then
		case "$ans" in
			n|N|no|No) APPLY_DE=0 ;;
		esac
	fi
	if [ -d "$SCRIPT_DIR/extras" ]; then
		printf "Extra to install (e.g. beam/beam-free-center, blank for none): "
		if read -r ans && [ -n "$ans" ]; then
			EXTRA="$ans"
			THEME_OVERRIDE=$(basename "$THEME")
		fi
	fi
}

if [ "$INTERACTIVE" = 1 ] || { [ -t 0 ] && [ -z "$THEME" ] && [ -z "$EXTRA" ]; }; then
	interactive_pick
fi

if [ -n "$EXTRA" ] && [ "$INTERACTIVE" = 0 ]; then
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
if [ -n "$EXTRA" ] && [ "$INTERACTIVE" = 1 ]; then
	install_extra
fi
