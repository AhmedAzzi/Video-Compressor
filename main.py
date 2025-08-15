import ffmpeg
import os
import sys
from pathlib import Path

class VideoCompressor:
    def __init__(self):
        self.target_size_gb = 3.8  # Target under 4GB with some buffer
        self.target_size_mb = self.target_size_gb * 1024
    
    def get_video_info(self, input_path):
        """Get video information including duration and current size"""
        try:
            probe = ffmpeg.probe(input_path)
            video_info = next(stream for stream in probe['streams'] if stream['codec_type'] == 'video')
            duration = float(probe['format']['duration'])
            size_mb = float(probe['format']['size']) / (1024 * 1024)
            
            return {
                'duration': duration,
                'size_mb': size_mb,
                'width': int(video_info['width']),
                'height': int(video_info['height']),
                'codec': video_info['codec_name']
            }
        except Exception as e:
            print(f"Error getting video info: {e}")
            return None
    
    def calculate_target_bitrate(self, duration_seconds, target_size_mb):
        """Calculate target bitrate to achieve desired file size"""
        # Convert MB to bits and account for audio bitrate (assume 128kbps)
        target_size_bits = target_size_mb * 8 * 1024 * 1024
        audio_bitrate = 128 * 1000  # 128 kbps
        audio_size_bits = audio_bitrate * duration_seconds
        
        # Available bits for video
        video_size_bits = target_size_bits - audio_size_bits
        
        # Target video bitrate in bps
        target_bitrate = int(video_size_bits / duration_seconds)
        
        # Convert to kbps
        return max(target_bitrate // 1000, 500)  # Minimum 500 kbps
    
    def compress_video(self, input_path, output_path=None, quality='medium'):
        """Compress video to target size"""
        if not os.path.exists(input_path):
            print(f"Error: Input file '{input_path}' not found!")
            return False
        
        # Get video information
        print("Analyzing video...")
        video_info = self.get_video_info(input_path)
        if not video_info:
            return False
        
        print(f"Original video:")
        print(f"  Size: {video_info['size_mb']:.2f} MB ({video_info['size_mb']/1024:.2f} GB)")
        print(f"  Duration: {video_info['duration']:.2f} seconds")
        print(f"  Resolution: {video_info['width']}x{video_info['height']}")
        print(f"  Codec: {video_info['codec']}")
        
        # Set output path if not provided
        if not output_path:
            input_file = Path(input_path)
            output_path = input_file.parent / f"{input_file.stem}_compressed{input_file.suffix}"
        
        # Calculate target bitrate
        target_bitrate = self.calculate_target_bitrate(video_info['duration'], self.target_size_mb)
        print(f"Target bitrate: {target_bitrate} kbps")
        
        # Compression settings based on quality
        settings = {
            'fast': {
                'preset': 'fast',
                'crf': 28,
                'scale': None
            },
            'medium': {
                'preset': 'medium',
                'crf': 23,
                'scale': self._get_scale_resolution(video_info['width'], video_info['height'])
            },
            'high': {
                'preset': 'slow',
                'crf': 20,
                'scale': self._get_scale_resolution(video_info['width'], video_info['height'])
            }
        }
        
        setting = settings.get(quality, settings['medium'])
        
        try:
            print(f"Compressing video with {quality} quality...")
            print("This may take a while depending on video length and quality settings...")
            
            # Build ffmpeg command
            input_stream = ffmpeg.input(input_path)
            
            # Apply scaling if needed
            if setting['scale']:
                video = input_stream.video.filter('scale', setting['scale'][0], setting['scale'][1])
            else:
                video = input_stream.video
            
            # Audio stream
            audio = input_stream.audio
            
            # Output with compression settings
            out = ffmpeg.output(
                video, audio,
                str(output_path),
                vcodec='libx264',
                acodec='aac',
                preset=setting['preset'],
                crf=setting['crf'],
                maxrate=f"{target_bitrate}k",
                bufsize=f"{target_bitrate * 2}k",
                audio_bitrate='128k',
                movflags='faststart'  # Optimize for streaming
            )
            
            # Run compression
            ffmpeg.run(out, overwrite_output=True, quiet=False)
            
            # Check output file
            if os.path.exists(output_path):
                output_info = self.get_video_info(output_path)
                if output_info:
                    print(f"\nCompression completed!")
                    print(f"Output file: {output_path}")
                    print(f"  Size: {output_info['size_mb']:.2f} MB ({output_info['size_mb']/1024:.2f} GB)")
                    print(f"  Resolution: {output_info['width']}x{output_info['height']}")
                    print(f"Compression ratio: {(video_info['size_mb'] / output_info['size_mb']):.2f}x")
                    
                    if output_info['size_mb'] / 1024 < 4.0:
                        print("✅ Video is ready for Telegram!")
                    else:
                        print("⚠️ Video is still over 4GB. Try 'fast' quality for more compression.")
                    
                    return True
            
            print("Error: Output file was not created.")
            return False
            
        except ffmpeg.Error as e:
            print(f"FFmpeg error: {e}")
            return False
        except Exception as e:
            print(f"Error during compression: {e}")
            return False
    
    def _get_scale_resolution(self, width, height):
        """Get appropriate scale resolution to reduce file size"""
        # Common resolution downsizing
        if width >= 3840:  # 4K
            return (1920, 1080)  # Scale to 1080p
        elif width >= 2560:  # 1440p
            return (1920, 1080)  # Scale to 1080p
        elif width >= 1920:  # 1080p
            return (1280, 720)   # Scale to 720p
        else:
            return None  # Keep original resolution

def main():
    compressor = VideoCompressor()
    
    if len(sys.argv) < 2:
        print("Video Compressor for Telegram")
        print("Usage: python video_compressor.py <input_video> [output_video] [quality]")
        print("Quality options: fast, medium, high (default: medium)")
        print("Example: python video_compressor.py input.mp4 output.mp4 medium")
        return
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    quality = sys.argv[3] if len(sys.argv) > 3 else 'medium'
    
    if quality not in ['fast', 'medium', 'high']:
        print("Invalid quality. Using 'medium'")
        quality = 'medium'
    
    success = compressor.compress_video(input_file, output_file, quality)
    
    if success:
        print("\n🎉 Video compression completed successfully!")
    else:
        print("\n❌ Video compression failed!")

if __name__ == "__main__":
    main()
