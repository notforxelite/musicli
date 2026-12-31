# MusiCLI
Steam music in your terminal! Basically bringing ytmusic to terminal with tui


# Features
1. Search songs in the CLI
2. Shows the top 5 results from yt music of your searched keywords
3. Arrow scrolling on search screen
4. Light blue titles with white highlight
5. Centered screen
6. Streams audio from YT Music with ytmusicapi
7. Now Playing screen with title and artist
8. Progress bar and time on now playing screen 
9. Pause with P or Space on now playing screen 
10. Seek 10s with A and D when song is playing 
11. Seek 1m with S and W when song is playing 
12. Help page with H, showing every control
13. Back to song list with L
14. New search with S from the list

# Setup
Termux: ( i use it)
1. Run `pkg install python mpv git`
2. Run `pip install ytmusicapi yt-dlp`

Windows:
1. Install Python, Git and mpv, and add mpv to PATH
2. Run `pip install windows-curses ytmusicapi yt-dlp`

Then:
1. Run `git clone https://github.com/notforxelite/musicli.git`
2. Run `cd musicli`
3. Run `python musicli.py`

# My Idea
I use wayy too much termux, and with a low end device streaming audio in the background is painful, it will keep getting killed. so i made a cli that runs on your terminal and uses ytmusicapi for basically ytmusic in terminal.

# How it works
it works with mvp, yt-dlp and ytmusicapi. you search in ytmusic , mpv streams it and curses give everything a clean screen

# AI Usage
only a few times to find the typos. like "none" instead of "None"

# Struggles
those typos broke many things, like It did work once, then it played and crashed when song ended .

# Demo
https://test.pypi.org/project/musicli-xelite/

1. Run `pip install ytmusicapi yt-dlp`
2. Run `pip install -i https://test.pypi.org/simple/ --no-deps musicli-xelite`
3. Run `musicli`

You also need mpv installed.

# Images
![MusiCLI screenshot](screenshot.png)


# Thank you
for reviewing my project!
