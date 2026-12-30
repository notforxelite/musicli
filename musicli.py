import curses
import subprocess
from ytmusicapi import YTMusic

def menu(stdscr, songs):
    curses.curs_set(0)
    curses.start_color()
    curses.init_pair(1, 117, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_BLACK, 15)
    pos = 0
    while True:
        stdscr.erase()
        stdscr.addstr(1, 2, "Enter: play  q: quit")
        width = stdscr.getmaxyx()[1] - 3
        for i in range(len(songs)):
            line = songs[i]["title"] + " - " + songs[i]["artists"][0]["name"]
            style = curses.color_pair(1)
            if i == pos:
                style = curses.color_pair(2)
            stdscr.addnstr(3 + i, 2, line, width, style)
        key = stdscr.getkey()
        if key == "KEY_UP":
            pos = (pos - 1) % len(songs)
        elif key == "KEY_DOWN":
            pos = (pos + 1) % len(songs)
        elif key == "\n":
            return pos
        elif key == "q":
            return None

query = input("Search: ")
songs = YTMusic().search(query, filter="songs")[:5]

while songs:
    choice = curses.wrapper(menu, songs)
    if choice is None:
        break
    url = "https://music.youtube.com/watch?v=" + songs[choice]["videoId"]
    subprocess.run(["mpv", "--no-video", url])
