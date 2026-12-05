from ytmusicapi import YTMusic
import yt_dlp

ytmusic = YTMusic()


def search_the_song(query: str):
    search_results = ytmusic.search(query, filter="songs", limit=10)
    return search_results


if __name__ == "__main__":
    song = input().strip()
    song = search_the_song(song)[0]
    print(song.get("videoId"))
    # print(get_audio_url(song))
