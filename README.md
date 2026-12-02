# LEGO World Video Starter

This project generates a brick-style LEGO-inspired world and exports a 60-second character video using Blender.

## Requirements
- Blender 4.1 or newer
- FFmpeg if Blender does not bundle it

## Create the Video
1. Install Blender from https://www.blender.org/download/
2. Download this repository.
3. Open a terminal in the repository folder.
4. Run:

```bash
blender --background --python scripts/build_world.py
```

The script will create `lego_world.mp4` in the `output` folder.

On Windows, if `blender` is not recognized, use the full Blender executable path, for example:

```powershell
& "C:\Program Files\Blender Foundation\Blender 4.1\blender.exe" --background --python scripts/build_world.py
```

## Inside Blender
You can also open Blender and use **Scripting → Open...**, select `scripts/build_world.py`, then press **Run Script**.

## Customize
Edit the constants near the top of `scripts/build_world.py`:

- `DURATION_SECONDS = 60`
- `FPS = 24`
- `OUTPUT_WIDTH = 1920`
- `OUTPUT_HEIGHT = 1080`

## Video Story
See [STORYBOARD.md](STORYBOARD.md) for the 60-second scene beats.

## Trademark Notice
This project is an unofficial, original brick-style creation. It does not use official LEGO assets and is not affiliated with or endorsed by the LEGO Group.
