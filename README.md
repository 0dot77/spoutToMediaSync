# spoutToMediaSync

Windows Spout sender helper for MediaSync. It watches a configured folder,
loads video or still image files, scales them to the configured output
resolution, and sends frames through Spout.

## Supported media

Video:

- `.mp4`
- `.mov`
- `.webm`
- `.mkv`
- `.avi`
- `.m4v`
- `.wmv`

Image:

- `.jpg`
- `.jpeg`
- `.png`
- `.bmp`
- `.tif`
- `.tiff`
- `.webp`

Still images are sent repeatedly at `image_fps` for
`image_duration_seconds` on each loop. The default is 30 fps for 10 seconds.

## Setup

1. Install Python 3.12+.
2. Run `install_requirements.bat`.
3. Put one media file into the configured source folder:
   - Left sender: `videos\left`
   - Right sender: `videos\right`
   - Single sender: project root, unless `sender_config.json` is changed
4. Run one of:
   - `start_left.bat`
   - `start_right.bat`
   - `start_sender_and_mediasync.bat`

If MediaSync is not found automatically, create `mediasync_path.txt` in this
folder and put the full `MediaSyncM2` folder path in that file.

## Config

Main config files:

- `sender_config.json`
- `sender_left.json`
- `sender_right.json`

Useful fields:

- `sender_name`: Spout sender name visible in MediaSync
- `target_width`, `target_height`: output resolution
- `scale_mode`: `stretch`, `contain`, or `cover`
- `video_folder`: watched source folder; kept for backward compatibility
- `file_extensions`: accepted video and image extensions
- `image_extensions`: extensions treated as still images
- `image_duration_seconds`: still-image display duration per loop
- `image_fps`: still-image send rate
- `loop`: repeat the media list

## Direct run

```bat
python spout_video_sender.py --config sender_left.json
python spout_video_sender.py --config sender_right.json
python spout_video_sender.py --config sender_config.json
```

Self-test:

```bat
python spout_video_sender.py --config sender_left.json --self-test
```
