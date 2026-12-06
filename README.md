# Cat Bike

A Burning Man bike with an illuminated cat head and Pixelblaze lighting.

## [Cat head →](cat-head/)

[![The current cat head from the front, in three-quarter view and in profile.](cat-head/references/v5.png)](cat-head/)

[**Fusion CAD**](cat-head/cad/cat-head-v5.f3d) · [**Build plan**](cat-head/PLAN.md) · [**Measurements**](cat-head/references/bike.md)

The V5 skeleton has an adjustable height, a flat base, mirrored eyes and
a continuous mouth. The next review is about which other panels should
glow. The preview illustrates the shell and lighting under consideration.

## Rest of the bike

- [Hardware](hardware/) — power, electronics, wiring and the controller enclosure
- [Bike lighting](software/pixelblaze-patterns/mvp-bike/) — maps and patterns
- [Project notes](docs/) · [Photos and concepts](assets/) · [Tests](tests/)

## Get the current CAD

Install Git LFS. To skip downloading historical CAD on a new checkout,
use these commands. The long-path setting supports the archive on Windows.

```sh
git lfs install
git clone -c core.longpaths=true -c lfs.fetchinclude="cat-head/cad/*" https://github.com/ibukeev/cat_bike.git
cd cat_bike
git lfs pull --include="cat-head/cad/*"
```

[Earlier head designs, print files and experiments](archive/cat-head-2026/)
are preserved separately. To download all historical LFS files in an
existing checkout, run `git lfs pull --include="*" --exclude=""`.
