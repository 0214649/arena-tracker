# arena-tracker

LoL Arena win tracker — https://0214649.github.io/arena-tracker/

Rebuild after a new patch (run inside tools/):

    python3 fetch_icons.py   # add new champs to ROSTER first; bump VER
    python3 build.py ../index.html

Progress lives in each visitor's browser localStorage; checked.json is only the baked-in default for first visit.
