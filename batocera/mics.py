#!/usr/bin/env python3
# installed by the ultrastar service
# Microphones for UltraStar.
#   mics.py assign <config.ini> <options.json>   give each player a microphone, from the ES options
#   mics.py features <es_features.cfg>           write the connected microphones into the ES options
import json, os, re, shutil, subprocess, sys
from xml.sax.saxutils import quoteattr

CFG = os.environ.get("USDX_CFG", "/userdata/system/configs/ultrastar")
PLAYERS = 4


def detect():
    """[{name, channels, external}] with the names UltraStar (SDL) gives them."""
    if os.environ.get("USDX_FAKE_MICS"):
        found = json.loads(os.environ["USDX_FAKE_MICS"])
    else:
        env = {**os.environ, "LC_ALL": "C", "XDG_RUNTIME_DIR": os.environ.get("XDG_RUNTIME_DIR", "/var/run")}
        out = subprocess.run(["pactl", "list", "sources"], capture_output=True, text=True, timeout=5, env=env).stdout
        found = []
        for block in out.split("Source #")[1:]:
            get = lambda k: (re.search(rf"^\s*{k}: (.*)$", block, re.M) or [None, ""])[1].strip()
            node = get("Name")
            if node.endswith(".monitor") or not node:
                continue
            ch = re.search(r"(\d+)ch", get("Sample Specification"))
            found.append({"desc": get("Description"), "channels": int(ch[1]) if ch else 1,
                          "external": not node.startswith("alsa_input.pci")})
    seen = {}
    for m in found:                      # SDL numbers identical names: "Mic", "Mic (2)"
        n = seen[m["desc"]] = seen.get(m["desc"], 0) + 1
        m["name"] = m["desc"] if n == 1 else f'{m["desc"]} ({n})'
    return found


def inputs(m):
    """What one player can be given: [(option value, label, device name, channels)]."""
    pair = m["channels"] >= 2 and re.search(r"singstar|usbmic", m["name"], re.I)
    if pair:
        return [(m["name"] + "|1", m["name"] + " (left)", m["name"], [1]),
                (m["name"] + "|2", m["name"] + " (right)", m["name"], [2])]
    return [(m["name"], m["name"], m["name"], list(range(1, min(m["channels"], 2) + 1)))]


def plan(mics, opts):
    """{player: (device name, channels)}"""
    available = [i for m in mics for i in inputs(m)]
    by_value = {i[0]: i for i in available}
    external = [i for m in mics if m["external"] for i in inputs(m)]
    result, auto = {}, []
    for p in range(1, PLAYERS + 1):
        choice = opts.get(f"usdx_mic_p{p}", "auto")
        if choice == "none":
            continue
        if choice in by_value and by_value[choice] not in result.values():
            result[p] = by_value[choice]
        else:                            # automatic, or the chosen microphone is not plugged in
            auto.append(p)
    free = [i for i in (external or available) if i not in result.values()]
    for p, i in zip(auto, free):
        result[p] = i
    return {p: (i[2], i[3]) for p, i in result.items()}


def assign(ini, opts):
    mics = detect()
    if not mics:
        return                           # nothing detected: leave UltraStar's settings alone
    wanted = plan(mics, opts)
    lines = open(ini, encoding="utf-8", errors="replace").read().splitlines()
    start = next((i for i, l in enumerate(lines) if l.strip() == "[Record]"), None)
    if start is None:
        lines += ["", "[Record]"]
        start = len(lines) - 1
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("[")), len(lines))
    body = [l for l in lines[start + 1:end] if l.strip() and not re.match(r"Channel\d+\[\d+\]=", l)]
    index = {m[2]: int(m[1]) for l in body if (m := re.match(r"DeviceName\[(\d+)\]=(.*)$", l))}
    for p, (name, channels) in sorted(wanted.items()):
        if name not in index:
            index[name] = max(index.values(), default=0) + 1
            n = index[name]
            body += [f"DeviceName[{n}]={name}", f"Input[{n}]=0", f"Latency[{n}]=-1"]
        body += [f"Channel{c}[{index[name]}]={p}" for c in channels]
    new = lines[:start + 1] + body + [""] + lines[end:]
    if new != lines:
        keep = os.path.join(CFG, "backups", "config.ini.before-mics")
        if not os.path.exists(keep):
            os.makedirs(os.path.dirname(keep), exist_ok=True)
            shutil.copy2(ini, keep)
        with open(ini + ".tmp", "w", encoding="utf-8") as f:
            f.write("\n".join(new) + "\n")
        os.replace(ini + ".tmp", ini)
    for p, (name, channels) in sorted(wanted.items()):
        print(f"player {p}: {name} {channels}", file=sys.stderr)


def features(path):
    store = os.path.join(CFG, "mics-seen.json")
    try:
        known = json.load(open(store))
    except (OSError, ValueError):
        known = []
    for m in detect():                   # a microphone seen once stays in the list while unplugged
        for value, label, _, _ in inputs(m):
            if [value, label] not in known:
                known.append([value, label])
    with open(store, "w") as f:
        json.dump(known, f)
    out = ["        <!-- microphones: begin -->"]
    for p in range(1, PLAYERS + 1):
        out.append(f'        <feature name="PLAYER {p} MICROPHONE" submenu="MICROPHONES" value="usdx_mic_p{p}" '
                   f'description="Automatic: USB microphones are given to the players in order. A microphone plugged in for the first time appears here after EmulationStation restarts.">')
        out.append('          <choice name="Automatic (default)" value="auto" />')
        out.append('          <choice name="None" value="none" />')
        out += [f"          <choice name={quoteattr(label)} value={quoteattr(value)} />" for value, label in known]
        out.append("        </feature>")
    out.append("        <!-- microphones: end -->")
    block = "\n".join(out)
    text = open(path, encoding="utf-8").read()
    pat = r"        <!-- microphones: begin -->.*?<!-- microphones: end -->"
    if re.search(pat, text, re.S):
        new = re.sub(pat, lambda _: block, text, flags=re.S)
    else:
        anchor = "      </system>"
        new = text.replace(anchor, block + "\n" + anchor, 1)
    if new != text:
        with open(path + ".tmp", "w", encoding="utf-8") as f:
            f.write(new)
        os.replace(path + ".tmp", path)


if __name__ == "__main__":
    if sys.argv[1] == "assign":
        assign(sys.argv[2], json.loads(sys.argv[3]))
    elif sys.argv[1] == "features":
        features(sys.argv[2])
