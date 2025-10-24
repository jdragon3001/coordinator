# Icons Needed for Build

To build the application with proper icons, you'll need to create/add the following files to this `assets/` directory:

## Required Icon Files

### Windows
- **icon.ico** - Multi-resolution ICO file (256x256 recommended)
  - Should include: 16x16, 32x32, 48x48, 64x64, 128x128, 256x256

### macOS
- **icon.icns** - ICNS file with multiple resolutions
  - Should include: 16x16, 32x32, 128x128, 256x256, 512x512, 1024x1024

### Linux
- **icon.png** - PNG file (512x512 or 1024x1024 recommended)

## Icon Design Suggestions

The icon should represent the app's purpose:
- Crosshair symbol (⊕)
- Grid overlay
- Coordinate axes (X/Y)
- Measurement/ruler theme
- Color scheme: Red (default crosshair color) or multicolor

## Tools for Creating Icons

### Online Tools
- [Icon Converter](https://www.convertico.com/) - Convert PNG to ICO
- [iConvert Icons](https://iconverticons.com/) - Create ICNS from PNG
- [Favicon Generator](https://realfavicongenerator.net/) - Multiple formats

### Desktop Tools
- **GIMP** - Free, cross-platform image editor
- **Inkscape** - Free vector graphics editor
- **Adobe Photoshop/Illustrator** - Professional tools
- **Affinity Designer** - Affordable alternative

### Quick Icon Generation

If you have a PNG source image (512x512 or larger):

```bash
# Install electron-icon-builder
npm install -g electron-icon-builder

# Generate all icons from a single PNG
electron-icon-builder --input=./source-icon.png --output=./assets/
```

## Temporary Placeholder

For development builds without custom icons, electron-builder will use Electron's default icon. The app will build successfully, but won't have a custom icon.

To skip icon errors during development, you can comment out the icon lines in `package.json` and `electron-builder.yml`.

## Creating a Simple Icon with GIMP

1. Create 512x512 canvas with transparent background
2. Draw crosshair with red lines (center cross)
3. Add subtle grid pattern in background
4. Export as PNG (icon.png)
5. Use online converters for ICO and ICNS

## License Considerations

Make sure any icon you use:
- Is created by you, OR
- Is licensed for commercial/open-source use
- Is properly attributed if required

Good sources for base icons:
- [Heroicons](https://heroicons.com/) - MIT licensed
- [Phosphor Icons](https://phosphoricons.com/) - MIT licensed
- [Lucide](https://lucide.dev/) - ISC licensed

