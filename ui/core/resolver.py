from ytmusicapi import YTMusic

ytmusic = YTMusic()


def search_the_song(query: str):
    search_results = ytmusic.search(query, filter="songs", limit=10)
    return search_results

def make_playlist(video_id: str) -> list:
    results= ytmusic.get_watch_playlist(videoId=video_id,limit=10,radio=False)
    queue = []
    if not results:
        pass
    for song in results.get('tracks'):
        queue.append(song)
    return queue

if __name__ == "__main__":
    song = input().strip()
    song = search_the_song(song)[0]
    re = str(song.get("videoId"))
    for song in make_playlist(re):
        print(song.get('title') + "|" + song.get('videoId'))
        print(song.get('length'))
