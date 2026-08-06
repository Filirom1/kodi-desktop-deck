{
  description = "Kodi Desktop Deck add-on";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.05";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
    in {
      packages = forAllSystems (system:
        let
          pkgs = import nixpkgs { inherit system; };
        in {
          default = pkgs.kodiPackages.callPackage ./default.nix { };
          kodi-desktop-deck = pkgs.kodiPackages.callPackage ./default.nix { };
        });
    };
}
