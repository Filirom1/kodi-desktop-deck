# Kodi Desktop Deck

Kodi Desktop Deck is a lightweight Kodi program add-on that turns standard freedesktop `.desktop` files into a visual launcher. It is useful for starting web apps, games, emulators, and local programs from Kodi while preserving their name, description, and artwork.

## Platform support

Kodi Desktop Deck is designed for Linux systems using freedesktop `.desktop` files and is only supported on Linux. macOS has not been tested. Android, Windows, and other non-Linux platforms are not supported.

## Features

- Scans a configurable folder for `.desktop` files.
- Uses `Name` and `Comment` for the Kodi label and description.
- Uses `Icon` as Kodi artwork (`icon`, `thumb`, `poster`, and `fanart`).
- Uses the system XDG Desktop directory by default, followed by the `kodi` subdirectory.
- Allows overriding the scanned folder in the add-on settings.
- Launches `Exec` commands through the shell and returns to Kodi when the command exits.

## Default directory

With an empty **Desktop entry folder** setting, the add-on resolves the system desktop directory in this order:

1. `XDG_DESKTOP_DIR` from the environment;
2. `XDG_DESKTOP_DIR` from `~/.config/user-dirs.dirs`;
3. `~/Desktop` as a fallback.

It then scans its `kodi` subdirectory. For example, on a French Linux desktop this is typically `~/Bureau/kodi`.

## Netflix example

Create `~/Bureau/kodi/netflix.desktop`:

```ini
[Desktop Entry]
Type=Application
Name=Netflix
Comment=Netflix in Firefox kiosk mode
Exec=/home/kodi/bin/netflix-kiosk
Icon=/home/kodi/Bureau/kodi/netflix.png
Terminal=false
Categories=AudioVideo;Video;
```

A simple launcher script could be:

```sh
#!/usr/bin/env sh
exec firefox --kiosk https://www.netflix.com/
```

Make the script executable, then place an image at the `Icon` path. Kodi will show the image in list and poster-style views.

### Starting graphical applications through systemd

Some graphical applications may fail when Kodi starts them as child processes, even though the same `.desktop` file works from the desktop environment. A useful workaround is to submit the application to the user's systemd manager with `systemd-run --user`. The manager is reached through the user session D-Bus, so the browser is no longer owned by Kodi and Kodi remains available after the browser closes.

For example, this variant starts Firefox as a transient user service while retaining the default Firefox profile:

```sh
#!/usr/bin/env sh
exec systemd-run --user --collect --quiet --service-type=exec \
	--unit=netflix-kiosk \
	--setenv="DISPLAY=${DISPLAY:-:0}" \
	--setenv="XAUTHORITY=${XAUTHORITY:-$HOME/.Xauthority}" \
	--setenv="XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}" \
	--setenv="HOME=$HOME" \
	firefox --kiosk https://www.netflix.com/
```

`--collect` removes the transient unit after Firefox exits. During troubleshooting, inspect it with `systemctl --user status netflix-kiosk`. Add `--property="StandardOutput=append:$HOME/.kodi/temp/netflix-kiosk.log"` and `--property="StandardError=append:$HOME/.kodi/temp/netflix-kiosk.log"` to retain the browser output in Kodi's temporary directory.

## Icons

`Icon` can be:

- an absolute image path;
- a relative image path next to the `.desktop` file;
- an icon name provided by the active Kodi theme.

## Installation

Package the directory as a Kodi add-on, or install it in Kodi's add-ons directory as `plugin.program.desktoplauncher`. Open it from **Add-ons → Program add-ons → Desktop Launcher**.

For a NixOS package definition, see the companion configuration in the original project.

## License

MIT.
