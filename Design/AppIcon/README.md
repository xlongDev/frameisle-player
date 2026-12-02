# Frameisle App Icon

This directory is the canonical, editable source for the Frameisle app icon.
It deliberately keeps source artwork separate from the icon used by the Xcode
target.

## Files

- `render_icon.py` is the deterministic source of the artwork: a bold white
  film frame on a bright indigo field, with a warm play key. The background is
  full-bleed so the icon reads at the same visual size as system icons on a
  dark Dock. It renders the 1024 px master and the three Apple Icon Composer
  layers from the same geometry.
- `Frameisle.icon` is the editable Apple Icon Composer document. Its three
  active layers preserve the approved artwork's geometry, colors, gradients,
  and optical vertical alignment. The discarded blueprint experiment is not
  included.
- `Frameisle-StaticMaster-1024.png` is the approved 1024 px opaque sRGB
  artwork. It contains no white rim and remains the full-bleed source from
  which the rounded variant is generated.
- `Frameisle-DisplayRounded-1024.png` is the baked-rounded RGBA master. It is
  the production AppIcon source and also the artwork used wherever the app,
  README, or website draws the logo itself. macOS normally recommends square
  layers and applies its own corner mask (`app-icons.md › Icon shape`), but
  third-party uninstallers read the raw PNG and showed Frameisle as a square.
  Baking a macOS-like rounded silhouette keeps those surfaces consistent. The
  artwork stays inside a safe area, so the system mask does not create a
  second visible corner or clip the film frame.
- `AppIcon.appiconset` is a directly usable, traditional macOS asset catalog
  export. It is also the icon set that ships in the app.
- `export-manifest.json` records hashes and export settings for reproducibility.

Icon Composer applies its own platform shell and edge treatment in previews and
compiled output. Those system effects cannot be disabled by editing the source
layers. For that reason, the production target uses the static asset catalog:
this removes the unwanted white shell without changing the approved artwork.

## Export

The exporter requires Python 3 and the pinned Pillow version. The optional
layer-reconstruction tool also uses the pinned NumPy version. Every size is
rendered directly from the baked-rounded 1024 px master with premultiplied
Lanczos resampling, so the transparent corners do not gain a bright or dark
halo. The export is RGBA with a deterministic sRGB chunk.

From the directory containing this README:

```sh
python3 -m pip install -r requirements.txt
python3 render_icon.py
python3 export_static_appicon.py
python3 export_static_appicon.py --check
python3 check_appicon.py
```

From the public repository root, update the Xcode target after changing the
master with:

```sh
python3 Design/AppIcon/export_static_appicon.py
rsync -a --delete Design/AppIcon/AppIcon.appiconset/ \
  Apps/Mac/Resources/Assets.xcassets/AppIcon.appiconset/
python3 Design/AppIcon/check_appicon.py \
  --shipping Apps/Mac/Resources/Assets.xcassets/AppIcon.appiconset
```

Edit `render_icon.py` to change the artwork, then rerun it to refresh the
master, the Icon Composer layers, the rounded display master, the in-app
`AppIconDisplay` imageset, and the rounded website assets.
`prepare_icon_composer_layers.py` only applies to the older flattened artwork
and must not be used for the current design.

Keep the editable source, static exports, and `export-manifest.json` together
when updating the icon. The Mac target consumes its asset catalog under
`Apps/Mac/Resources`; exporting and checking the artwork is a separate step
from compiling the application.
