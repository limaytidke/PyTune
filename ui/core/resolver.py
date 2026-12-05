from ytmusicapi import YTMusic
import yt_dlp

ytmusic = YTMusic()

def search_song(query: str):
    search_results = ytmusic.search(query,filter="songs",limit=10)
    return search_results

def get_audio_url(video_id: str):
    url = f"https://www.youtube.com/watch?v={video_id}"
    opts = {
            "format" : "bestaudio/best",
            "quiet" : True,
            "no_warnings" : True,
            }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
        if not info:
            return None
        if info.get("url"):
            return info.get('url')

if __name__ == "__main__":
    song = input().strip()
    song = search_song(song)[0]
    print(song.get('videoId'))
    #print(get_audio_url(song))

