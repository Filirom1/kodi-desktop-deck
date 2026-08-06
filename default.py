# -*- coding: utf-8 -*-
"""Kodi plugin which displays and launches freedesktop .desktop files."""

import configparser
import os
import shlex
import sys
from urllib.parse import parse_qs, quote, unquote

import xbmc
import xbmcaddon
import xbmcgui
import xbmcplugin


ADDON = xbmcaddon.Addon()
HANDLE = int(sys.argv[1])
LOG_FILE = os.path.join(os.path.expanduser("~"), ".kodi", "temp", "desktoplauncher.log")


def log(message, level=xbmc.LOGINFO):
    xbmc.log("[Desktop Launcher] %s" % message, level)


def setting_path():
    configured_path = ADDON.getSetting("desktop_path").strip()
    if configured_path:
        return os.path.abspath(os.path.expanduser(configured_path))

    desktop_dir = os.environ.get("XDG_DESKTOP_DIR", "")
    if not desktop_dir:
        user_dirs_file = os.path.join(os.path.expanduser("~"), ".config", "user-dirs.dirs")
        try:
            with open(user_dirs_file, encoding="utf-8") as user_dirs:
                for line in user_dirs:
                    if line.startswith("XDG_DESKTOP_DIR="):
                        desktop_dir = line.split("=", 1)[1].strip().strip('"')
                        desktop_dir = desktop_dir.replace("$HOME", os.path.expanduser("~"))
                        break
        except OSError:
            pass

    return os.path.join(os.path.expanduser(desktop_dir or "~/Desktop"), "kodi")


def localized(parser, key, fallback=""):
    # Prefer the Kodi user's language, then the mandatory unqualified key.
    for language in ("fr_FR", "fr", "en_US", "en"):
        value = parser.get("Desktop Entry", "%s[%s]" % (key, language), fallback="")
        if value:
            return value
    return parser.get("Desktop Entry", key, fallback=fallback).strip()


def read_desktop(path):
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.optionxform = str
    try:
        with open(path, encoding="utf-8") as desktop_file:
            parser.read_file(desktop_file)
        entry = parser["Desktop Entry"]
        if entry.get("Type", "Application") != "Application":
            return None
        if entry.get("Hidden", "false").lower() == "true":
            return None
        if entry.get("NoDisplay", "false").lower() == "true":
            return None
        desktop_entry = {
            "path": path,
            "name": localized(parser, "Name", os.path.splitext(os.path.basename(path))[0]),
            "description": localized(parser, "Comment", ""),
            "icon": entry.get("Icon", ""),
            "exec": entry.get("Exec", ""),
            "working_dir": entry.get("Path", ""),
            "terminal": entry.get("Terminal", "false").lower() == "true",
        }
        log("Read desktop entry %s with Name=%r" % (path, desktop_entry["name"]))
        return desktop_entry
    except (OSError, UnicodeError, configparser.Error, KeyError) as error:
        log("Cannot read %s: %s" % (path, error), xbmc.LOGERROR)
        return None


def icon_path(icon, desktop_path=None):
    if not icon:
        return os.path.join(ADDON.getAddonInfo("path"), "icon.png")
    if os.path.isabs(icon) or os.path.exists(icon):
        return icon
    if desktop_path:
        alongside = os.path.join(os.path.dirname(desktop_path), icon)
        if os.path.exists(alongside):
            return alongside
    # Theme lookup is handled by Kodi when the icon is a theme name.
    return icon


def list_desktops():
    path = setting_path()
    if not os.path.isdir(path):
        xbmcgui.Dialog().notification(
            ADDON.getAddonInfo("name"),
            "Dossier absent : %s" % path,
            xbmcgui.NOTIFICATION_WARNING,
            5000,
        )
        return

    entries = []
    for filename in os.listdir(path):
        if filename.lower().endswith(".desktop"):
            entry = read_desktop(os.path.join(path, filename))
            if entry and entry["exec"]:
                entries.append(entry)

    for entry in sorted(entries, key=lambda item: item["name"].casefold()):
        log("Adding Kodi item with label=%r" % entry["name"])
        item = xbmcgui.ListItem(label=entry["name"], label2=entry["description"])
        icon = icon_path(entry["icon"], entry["path"])
        item.setArt({
            "icon": icon,
            "thumb": icon,
            "poster": icon,
            "fanart": icon,
        })
        item.setInfo("program", {
            "title": entry["name"],
            "plot": entry["description"],
            "genre": "Application",
        })
        # This is a plugin navigation URL, not media for Kodi's player.  Marking
        # it playable makes Kodi send the URL to VideoPlayer instead of running
        # this plugin again with action=launch.
        item.setProperty("IsPlayable", "false")
        item.addContextMenuItems([
            ("Configurer le dossier", "Addon.OpenSettings(%s)" % ADDON.getAddonInfo("id")),
        ])
        url = "%s?action=launch&desktop=%s" % (sys.argv[0], quote(entry["path"], safe=""))
        xbmcplugin.addDirectoryItem(HANDLE, url, item, isFolder=False)

    xbmcplugin.setContent(HANDLE, "programs")
    xbmcplugin.endOfDirectory(HANDLE)


def launch(entry):
    command = entry["exec"]
    # Desktop Exec field codes are meaningful to file managers, not here.
    command = command.replace("%U", "").replace("%u", "").replace("%F", "").replace("%f", "").strip()
    try:
        if not shlex.split(command):
            return
        log("Launching %s from %s: %s" % (entry["name"], entry["path"], command))
        # Use the same launch technique as Basic Launcher.  Kodi waits here
        # until the application exits, then returns to its interface.
        result = os.system("%s >> %s 2>&1" % (command, shlex.quote(LOG_FILE)))
        log("Command exited with status %d" % result)
    except (OSError, ValueError) as error:
        log("Unable to launch %s: %s" % (entry["path"], error), xbmc.LOGERROR)
        xbmcgui.Dialog().notification(
            ADDON.getAddonInfo("name"), str(error), xbmcgui.NOTIFICATION_ERROR, 5000
        )


def main():
    params = {key: values[0] for key, values in parse_qs(sys.argv[2][1:]).items() if values}
    if params.get("action") == "launch":
        path = unquote(params.get("desktop", ""))
        entry = read_desktop(path)
        if entry:
            launch(entry)
        return
    else:
        list_desktops()


if __name__ == "__main__":
    main()
