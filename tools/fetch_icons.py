#!/usr/bin/env python3
"""Download LoL champion square icons from Data Dragon, resize, emit JSON of data URIs."""
import json, io, base64, urllib.request, concurrent.futures, sys
from PIL import Image

VER = "16.14.1"
OUT = "./icons.json"

# The user's client roster, from the screenshots (173 champions).
ROSTER = [
 "Aatrox","Ahri","Akali","Akshan","Alistar","Ambessa","Amumu","Anivia","Annie","Aphelios",
 "Ashe","Aurelion Sol","Aurora","Azir","Bard","Bel'Veth","Blitzcrank","Brand","Braum","Briar",
 "Caitlyn","Camille","Cassiopeia","Cho'Gath","Corki","Darius","Diana","Dr. Mundo","Draven","Ekko",
 "Elise","Evelynn","Ezreal","Fiddlesticks","Fiora","Fizz","Galio","Gangplank","Garen","Gnar",
 "Gragas","Graves","Gwen","Hecarim","Heimerdinger","Hwei","Illaoi","Irelia","Ivern","Janna",
 "Jarvan IV","Jax","Jayce","Jhin","Jinx","K'Sante","Kai'Sa","Kalista","Karma","Karthus",
 "Kassadin","Katarina","Kayle","Kayn","Kennen","Kha'Zix","Kindred","Kled","Kog'Maw","LeBlanc",
 "Lee Sin","Leona","Lillia","Lissandra","Locke","Lucian","Lulu","Lux","Malphite","Malzahar",
 "Maokai","Master Yi","Mel","Milio","Miss Fortune","Mordekaiser","Morgana","Naafiri","Nami","Nasus",
 "Nautilus","Neeko","Nidalee","Nilah","Nocturne","Nunu & Willump","Olaf","Orianna","Ornn","Pantheon",
 "Poppy","Pyke","Qiyana","Quinn","Rakan","Rammus","Rek'Sai","Rell","Renata Glasc","Renekton",
 "Rengar","Riven","Rumble","Ryze","Samira","Sejuani","Senna","Seraphine","Sett","Shaco",
 "Shen","Shyvana","Singed","Sion","Sivir","Skarner","Smolder","Sona","Soraka","Swain",
 "Sylas","Syndra","Tahm Kench","Taliyah","Talon","Taric","Teemo","Thresh","Tristana","Trundle",
 "Tryndamere","Twisted Fate","Twitch","Udyr","Urgot","Varus","Vayne","Veigar","Vel'Koz","Vex",
 "Vi","Viego","Viktor","Vladimir","Volibear","Warwick","Wukong","Xayah","Xerath","Xin Zhao",
 "Yasuo","Yone","Yorick","Yunara","Yuumi","Zaahen","Zac","Zed","Zeri","Ziggs",
 "Zilean","Zoe","Zyra",
]

def norm(s):
    return "".join(ch for ch in s.lower() if ch.isalnum())

# Build display-name -> ddragon id map from champion.json
url = f"https://ddragon.leagueoflegends.com/cdn/{VER}/data/en_US/champion.json"
data = json.load(urllib.request.urlopen(url, timeout=30))["data"]
by_name = {}
for cid, c in data.items():
    by_name[norm(c["name"])] = cid
    by_name[norm(cid)] = cid

def resolve(name):
    n = norm(name)
    if n in by_name: return by_name[n]
    # common alias fallbacks
    aliases = {"wukong": "MonkeyKing", "nunuwillump": "Nunu", "renataglasc": "Renata"}
    return aliases.get(n)

def fetch(name):
    cid = resolve(name)
    if not cid:
        return name, None
    try:
        raw = urllib.request.urlopen(
            f"https://ddragon.leagueoflegends.com/cdn/{VER}/img/champion/{cid}.png", timeout=30).read()
        img = Image.open(io.BytesIO(raw)).convert("RGB").resize((72, 72), Image.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=82, optimize=True)
        return name, "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception as e:
        return name, None

out, missing = {}, []
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
    for name, uri in ex.map(fetch, ROSTER):
        if uri: out[name] = uri
        else: missing.append(name)

json.dump(out, open(OUT, "w"))
total = sum(len(v) for v in out.values())
print(f"got {len(out)}/{len(ROSTER)} icons, ~{total//1024} KB total")
print("missing:", missing)
