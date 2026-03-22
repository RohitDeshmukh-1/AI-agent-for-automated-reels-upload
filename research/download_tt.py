import yt_dlp
import os

def download_tiktok(url: str, output_folder: str = "research/clips"):
    """Download a TikTok video without watermark using yt-dlp."""
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        
    ydl_opts = {
        'format': 'bestvideo+bestaudio/best',
        'outtmpl': f'{output_folder}/%(title).50s.%(ext)s',
        'noplaylist': True,
        'quiet': False
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        print(f"Downloading: {url}")
        ydl.download([url])
    print(f"Download complete! Check {output_folder}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        download_tiktok(sys.argv[1])
    else:
        print("Usage: python research/download_tt.py <TIKTOK_URL>")
        # Example URL to show it works
        # download_tiktok("https://www.tiktok.com/@openai/video/7335967160759020842")
