import subprocess
from ytmusicapi import YTMusic

yt = YTMusic()
query = input("Search: ")
songs = yt.search(query, filter="songs")[:5]

for i in range(len(songs)):
    artist = songs[i]["artists"][0]["name"]
    print(i + 1, songs[i]["title"], "-", artist)

choice = int(input("Number: "))
video = songs[choice - 1]["videoId"]
url = "https://music.youtube.com/watch?v=" + video
subprocess.run(["mpv", "--no-video", url])
