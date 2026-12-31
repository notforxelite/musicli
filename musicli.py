import curses
import json
import os
import socket
import subprocess
import tempfile
from ytmusicapi import YTMusic

if os.name == "nt":
    SOCK = r"\\.\pipe\musicli"
else:
    SOCK = os.path.join(tempfile.gettempdir(), "musicli.sock")

HELP = [
    "P / Space : pause, play",
    "D : forward 10s",
    "A : back 10s",
    "W : forward 1m",
    "S : back 1m",
    "L : song list",
    "B : back to now playing",
    "Q : quit to terminal",
]

def answer(f):
    for line in iter(f.readline, b""):
        reply = json.loads(line)
        if reply.get("request_id") == 1:
            return reply.get("data")

def ask(command):
    msg = (json.dumps({"command": command, "request_id": 1}) + "\n").encode()
    try:
        if os.name == "nt":
            with open(SOCK, "r+b", buffering=0) as f:
                f.write(msg)
                return answer(f)
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(1)
            s.connect(SOCK)
            s.sendall(msg)
            return answer(s.makefile("rb"))
    except OSError:
        return None

def clock(sec):
    sec = int(sec or 0)
    return f"{sec // 60}:{sec % 60:02}"

def center(stdscr, y, text, style=0):
    h, w = stdscr.getmaxyx()
    x = max(0, (w - len(text)) // 2)
    if y < h:
        try:
            stdscr.addnstr(y, x, text, max(1, w - x - 1), style)
        except curses.error:
            pass

def top_row(stdscr, rows):
    return max(0, (stdscr.getmaxyx()[0] - rows) // 2)

def draw_help(stdscr):
    top = top_row(stdscr, len(HELP) + 2)
    center(stdscr, top, "HELP", curses.A_BOLD)
    size = max(len(line) for line in HELP)
    for i in range(len(HELP)):
        center(stdscr, top + 2 + i, HELP[i].ljust(size))

def draw_player(stdscr, song):
    pos = ask(["get_property", "time-pos"])
    dur = ask(["get_property", "duration"])
    status = "Now Playing"
    if pos is None:
        status = "Loading..."
    elif ask(["get_property", "pause"]):
        status = "Paused"
    size = max(1, min(30, stdscr.getmaxyx()[1] - 4))
    filled = 0
    if pos and dur:
        filled = int(size * pos / dur)
    bar = "#" * filled + "-" * (size - filled)

    top = top_row(stdscr, 8)
    center(stdscr, top, status)
    center(stdscr, top + 2, song["title"], curses.color_pair(1) | curses.A_BOLD)
    center(stdscr, top + 3, song["artists"][0]["name"])
    center(stdscr, top + 4, bar, curses.color_pair(1))
    center(stdscr, top + 5, clock(pos) + " / " + clock(dur))
    center(stdscr, top + 7, "Press h for help")

def play(stdscr, song):
    url = "https://music.youtube.com/watch?v=" + song["videoId"]
    proc = subprocess.Popen(
        ["mpv", "--no-video", "--no-terminal", "--input-ipc-server=" + SOCK, url],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    stdscr.timeout(500)
    show_help = False
    try:
        while proc.poll() is None:
            stdscr.erase()
            if show_help:
                draw_help(stdscr)
            else:
                draw_player(stdscr, song)
            try:
                key = stdscr.getkey().lower()
            except curses.error:
                continue
            if key == "h":
                show_help = True
            elif key == "b":
                show_help = False
            elif key in (" ", "p"):
                ask(["cycle", "pause"])
            elif key == "d":
                ask(["seek", 10])
            elif key == "a":
                ask(["seek", -10])
            elif key == "w":
                ask(["seek", 60])
            elif key == "s":
                ask(["seek", -60])
            elif key == "l":
                break
            elif key == "q":
                return True
    finally:
        proc.terminate()
        proc.wait()
        stdscr.timeout(-1)
    return False

def search(stdscr, yt):
    text = ""
    message = ""
    while True:
        stdscr.erase()
        top = top_row(stdscr, 6)
        center(stdscr, top, "MusiCLI", curses.color_pair(1) | curses.A_BOLD)
        center(stdscr, top + 2, "Search: " + text + "_")
        center(stdscr, top + 4, message)
        center(stdscr, top + 5, "Enter: search  Esc: quit")
        key = stdscr.get_wch()
        if key in ("\n", "\r") and text.strip():
            stdscr.erase()
            center(stdscr, top + 2, "Searching...")
            stdscr.refresh()
            try:
                songs = yt.search(text, filter="songs")[:5]
            except Exception:
                message = "Search failed, check internet"
                continue
            if songs:
                return songs
            message = "No songs found"
        elif key == "\x1b":
            return None
        elif key in (curses.KEY_BACKSPACE, "\x7f", "\b"):
            text = text[:-1]
        elif isinstance(key, str) and key.isprintable():
            text = text + key

def menu(stdscr, songs, pos):
    while True:
        stdscr.erase()
        top = top_row(stdscr, len(songs) + 2)
        center(stdscr, top, "Enter: play  s: search  q: quit")
        for i in range(len(songs)):
            line = songs[i]["title"] + " - " + songs[i]["artists"][0]["name"]
            style = curses.color_pair(1)
            if i == pos:
                style = curses.color_pair(2)
            center(stdscr, top + 2 + i, line, style)
        key = stdscr.getkey()
        if key == "KEY_UP":
            pos = (pos - 1) % len(songs)
        elif key == "KEY_DOWN":
            pos = (pos + 1) % len(songs)
        elif key in ("\n", "\r"):
            return pos
        elif key in ("s", "S"):
            return -1
        elif key in ("q", "Q"):
            return None

def app(stdscr, yt):
    curses.curs_set(0)
    if hasattr(curses, "set_escdelay"):
        curses.set_escdelay(25)
    curses.start_color()
    blue, white = curses.COLOR_CYAN, curses.COLOR_WHITE
    if curses.COLORS >= 256:
        blue, white = 117, 15
    curses.init_pair(1, blue, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_BLACK, white)
    songs = search(stdscr, yt)
    choice = 0
    while songs:
        choice = menu(stdscr, songs, choice)
        if choice is None:
            break
        if choice == -1:
            songs = search(stdscr, yt)
            choice = 0
        elif play(stdscr, songs[choice]):
            break

curses.wrapper(app, YTMusic())
