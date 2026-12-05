from ytmusicapi import YTMusic
import json

ytmusic = YTMusic()

def search_song(query: str):
    search_results = ytmusic.search(query,filter="songs",limit=10)
    return search_results

if __name__ == "__main__":
    song = input().strip()
    print(search_song(song))

