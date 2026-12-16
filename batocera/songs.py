#!/usr/bin/env python3
# installed by the ultrastar service
# Fills gamelist.xml for a system that lists UltraStar song files (.txt) as games: name, cover, video,
# year, genre from the song file; .txt files that are not songs are hidden. No file is created per
# song. Existing entries are never modified; entries of deleted .txt files are removed.
import glob, os, re, shutil, time, urllib.request, xml.etree.ElementTree as ET

ROMS = os.environ.get("USDX_ROMS", "/userdata/roms/karaoke")
CFG = os.environ.get("USDX_CFG", "/userdata/system/configs/ultrastar")
GL = os.path.join(ROMS, "gamelist.xml")


def read_text(path):
    data = open(path, "rb").read()
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", "replace")


def headers(text):
    h = {}
    for line in text.splitlines():
        m = re.match(r"\s*#([A-Za-z0-9]+)\s*:(.*)", line)
        if m:
            h.setdefault(m.group(1).upper(), m.group(2).strip())
    return h


def media(song, h, key, pattern):
    d = os.path.dirname(song)
    named = h.get(key)
    if named and os.path.isfile(os.path.join(d, named)):
        return os.path.join(d, named)
    found = sorted(glob.glob(os.path.join(glob.escape(d), pattern)))
    return found[0] if found else None


def rel(path):
    return "./" + os.path.relpath(path, ROMS)


def entry(path):
    text = read_text(path)
    h = headers(text)
    g = ET.Element("game")
    fields = [("path", rel(path))]
    if h.get("TITLE") and h.get("ARTIST") and (h.get("MP3") or h.get("AUDIO")):
        duet = re.search(r"(?m)^\s*P\s?1", text) or "[MULTI]" in os.path.basename(path).upper()
        year = h.get("YEAR", "")
        cover = media(path, h, "COVER", "*[[]CO].*")
        video = media(path, h, "VIDEO", "*.mp4")
        fields += [("name", f'{h["ARTIST"]} - {h["TITLE"].replace("[MULTI]", "").strip()}' + (" (Duo)" if duet else "")),
                   ("developer", h["ARTIST"]), ("genre", h.get("GENRE")),
                   ("releasedate", f"{year}0101T000000" if re.fullmatch(r"\d{4}", year) else None),
                   ("players", "2" if duet else None),
                   ("image", rel(cover) if cover else None), ("thumbnail", rel(cover) if cover else None),
                   ("video", rel(video) if video else None)]
    else:
        fields += [("name", os.path.basename(path)), ("hidden", "true")]
    for tag, value in fields:
        if value:
            ET.SubElement(g, tag).text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", value)
    return g


def es(path):
    try:
        return urllib.request.urlopen("http://127.0.0.1:1234" + path, timeout=30).read()
    except Exception:
        return None


def files():
    for root, dirs, names in os.walk(ROMS):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for f in sorted(names):
            if f.lower().endswith(".txt") and not f.startswith("."):
                yield os.path.join(root, f)


def load():
    return ET.parse(GL) if os.path.exists(GL) else ET.ElementTree(ET.Element("gameList"))


def changes(root):
    present = {rel(p): p for p in files()}
    known = {(g.findtext("path") or "").strip(): g for g in root.findall("game")}
    add = [p for r, p in present.items() if r not in known]
    drop = [g for r, g in known.items() if r.lower().endswith(".txt") and r not in present]
    return present, add, drop


present, add, drop = changes(load().getroot())
if add or drop:
    # EmulationStation keeps gamelists in memory: let it write what it holds first
    running = es("/runningGame") is not None
    if running and os.path.exists(GL):
        es("/reloadgames")
        time.sleep(5)
    tree = load()
    root = tree.getroot()
    present, add, drop = changes(root)
    for g in drop:
        root.remove(g)
    for g in [g for g in root.findall("game") if (g.findtext("path") or "").strip() in {rel(p) for p in add}]:
        root.remove(g)
    for p in add:
        root.append(entry(p))
    if os.path.exists(GL):
        os.makedirs(os.path.join(CFG, "backups"), exist_ok=True)
        shutil.copy2(GL, os.path.join(CFG, "backups", time.strftime("gamelist-songs-%Y%m%d-%H%M%S.xml")))
    ET.indent(tree, space="\t")
    tree.write(GL + ".tmp", encoding="utf-8", xml_declaration=True)
    os.replace(GL + ".tmp", GL)
    if running:
        es("/reloadgames")

print(f"{len(present)} .txt, {len(add)} added, {len(drop)} removed")
