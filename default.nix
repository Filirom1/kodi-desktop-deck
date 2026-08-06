{ lib, buildKodiAddon }:

buildKodiAddon {
  pname = "desktoplauncher";
  namespace = "plugin.program.desktoplauncher";
  version = "1.0.1";

  src = ./.;

  dontBuild = true;

  meta = with lib; {
    description = "Kodi launcher for freedesktop desktop entries";
    homepage = "https://github.com/Filirom1/kodi-desktop-deck";
    license = licenses.mit;
    platforms = platforms.all;
  };
}
