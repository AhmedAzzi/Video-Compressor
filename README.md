# Video Compressor for Telegram

## Overview

This project is a Python-based video compression tool designed to optimize videos for Telegram. It ensures that videos are compressed to fit under Telegram's 4GB file size limit while maintaining good quality. The tool uses the `ffmpeg` library for video processing and provides flexible quality options.

## Features

- **Target Size**: Compress videos to fit under 4GB with a buffer.
- **Quality Options**: Choose between `fast`, `medium`, and `high` quality settings.
- **Resolution Scaling**: Automatically downscales videos to reduce file size while preserving aspect ratio.
- **Bitrate Calculation**: Dynamically calculates the optimal bitrate for compression.
- **Audio Optimization**: Ensures audio is compressed to 128kbps for efficient file size reduction.
- **Streaming Optimization**: Outputs videos optimized for streaming with `faststart` flags.

## Requirements

- Python 3.7 or higher
- `ffmpeg` installed on your system
- Python dependencies:
  - `ffmpeg-python`

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/yourusername/video-compressor.git
   cd video-compressor
   ```

2. Install the required Python packages:

   ```bash
   pip install -r requirements.txt
   ```

3. Ensure `ffmpeg` is installed on your system. For Linux:

   ```bash
   sudo apt update
   sudo apt install ffmpeg
   ```

## Usage

Run the script with the following command:

```bash
python main.py <input_video> [output_video] [quality]
```

### Arguments

- `<input_video>`: Path to the input video file.
- `[output_video]`: (Optional) Path to save the compressed video. Defaults to `<input_video>_compressed`.
- `[quality]`: (Optional) Compression quality. Options: `fast`, `medium`, `high`. Default: `medium`.

### Example

```bash
python main.py input.mp4 output.mp4 medium
```

## Quality Options

| Quality | Description                          | Preset | CRF | Resolution Scaling |
|---------|--------------------------------------|--------|-----|--------------------|
| Fast    | Fastest compression, lower quality  | fast   | 28  | None               |
| Medium  | Balanced compression and quality    | medium | 23  | Downscale if needed|
| High    | Slowest compression, best quality   | slow   | 20  | Downscale if needed|

## Output

- The compressed video will be saved to the specified output path.
- The script will display details about the original and compressed video, including size, resolution, and compression ratio.

## Example Output

```plaintext
Analyzing video...
Original video:
  Size: 5.20 GB
  Duration: 1200.00 seconds
  Resolution: 1920x1080
  Codec: h264

Target bitrate: 3500 kbps
Compressing video with medium quality...
This may take a while depending on video length and quality settings...

Compression completed!
Output file: output.mp4
  Size: 3.80 GB
  Resolution: 1280x720
Compression ratio: 1.37x
✅ Video is ready for Telegram!
```

## Troubleshooting

- **Error: Input file not found**: Ensure the input file path is correct.
- **FFmpeg error**: Verify that `ffmpeg` is installed and accessible from the command line.
- **Output file too large**: Try using the `fast` quality setting for more compression.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Feel free to open issues or submit pull requests to improve the tool.
