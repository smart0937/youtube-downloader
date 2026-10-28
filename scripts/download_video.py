import yt_dlp
import sys
import os

def download_video(url, output_path='/mnt/f/Download/YouTube', resolution='720p', subtitles=False, video_format=None, audio_format=None):
    if video_format and audio_format:
        selected_format = f'{video_format}+{audio_format}'
    else:
        res_map = {
            '720p': 'bestvideo[width=720]+bestaudio/bestvideo[height=720]+bestaudio/best',
            '1080p': 'bestvideo[width=1080]+bestaudio/bestvideo[height=1080]+bestaudio/best',
            'best': 'bestvideo+bestaudio/best'
        }
    selected_format = res_map.get(resolution, res_map['720p'])
    ydl_opts = {
        'format': selected_format,
        'outtmpl': f'{output_path}/%(title)s [%(id)s].%(ext)s',
        'merge_output_format': 'mp4',
        'postprocessors': [{
            'key': 'FFmpegVideoConvertor',
            'preferedformat': 'mp4',
        }],
        'writesubtitles': False,
        'writeautomaticsubs': False,
        'quiet': False,
        'no_warnings': False,
    }
    if subtitles:
        ydl_opts.update({
            'writesubtitles': True,
            'writeautomaticsubs': True,
            'subtitleslangs': ['zh-Hant', 'zh-Hans', 'en'],
            'postprocessors': [{
                'key': 'FFmpegSubtitlesConvertor',
                'format': 'srt',
            }],
        })
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print(f"Starting download: {url}")
            ydl.download([url])
            print("Download completed successfully.")
    except Exception as e:
        print(f"Error occurred: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 download_video.py <url> [output_path] [resolution] [subtitles: true/false] [video_format] [audio_format]")
        sys.exit(1)
    url = sys.argv[1]
    out_path = sys.argv[2] if len(sys.argv) > 2 else '/mnt/f/Download/YouTube'
    res = sys.argv[3] if len(sys.argv) > 3 else '720p'
    subs = sys.argv[4].lower() == 'true' if len(sys.argv) > 4 else False
    video_format = sys.argv[5] if len(sys.argv) > 5 else None
    audio_format = sys.argv[6] if len(sys.argv) > 6 else None
    os.makedirs(out_path, exist_ok=True)
    download_video(url, out_path, res, subs, video_format, audio_format)
