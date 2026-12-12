#!/usr/bin/env python3
"""Build an L×Box-compatible URI subscription from public proxy/VPN feeds."""
import base64, json, re, urllib.request
from pathlib import Path

UA = "Mozilla/5.0 (compatible; LxBoxFeedBuilder/1.0)"
TIMEOUT = 25

SOURCES = [
    # URI-per-line feeds: preserve the protocol schemes.
    ("Monosans", "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/all.txt", "uri"),
    ("FusionProxies", "https://raw.githubusercontent.com/FusionProxies/free-proxy-list/main/proxies/all.txt", "uri"),
    ("MADEVAL", "https://raw.githubusercontent.com/MADEVAL/free-proxy-list/main/mix.txt", "uri"),
    ("Maximilianfeix", "https://raw.githubusercontent.com/maximilianfeix/free-proxy-list/main/all.txt", "uri"),
    # Structured feeds: determine protocol from each JSON record.
    ("HProxy", "https://raw.githubusercontent.com/hproxy-com/free-proxy-list/main/all.json", "json"),
    ("Dahono", "https://raw.githubusercontent.com/Dahono-com/free-proxy-list/main/proxies/proxies.json", "json"),
    # VPN configurations (universal URI subscription formats).
    ("Igareck BLACK VLESS mobile", "https://gitlab.com/igareck/vpn-configs-for-russia/-/raw/main/BLACK_VLESS_RUS_mobile.txt", "vpn"),
    ("Igareck BLACK SS all", "https://gitlab.com/igareck/vpn-configs-for-russia/-/raw/main/BLACK_SS%2BAll_RUS.txt", "vpn"),
    ("Igareck WHITE CIDR all", "https://gitlab.com/igareck/vpn-configs-for-russia/-/raw/main/WHITE-CIDR-RU-all.txt", "vpn"),
    ("Igareck WHITE SNI all", "https://gitlab.com/igareck/vpn-configs-for-russia/-/raw/main/WHITE-SNI-RU-all.txt", "vpn"),
]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.read()

def valid_uri(line):
    line = line.strip().strip('"').strip("'")
    if re.match(r'^(vless|vmess|trojan|ss|ssr|hysteria2|hy2|tuic|naive|anytls|ssh|wireguard|awg|amneziawg|masque|socks|socks4|socks5|proxy-http|proxy-https)://', line, re.I):
        return line
    return None

def walk_json(obj, out):
    if isinstance(obj, dict):
        # common schema fields in public proxy feeds
        proxy = obj.get("proxy") or obj.get("uri") or obj.get("url")
        proto = (obj.get("protocol") or obj.get("type") or "").lower()
        if proxy and isinstance(proxy, str):
            u = valid_uri(proxy)
            if u:
                out.add(u)
            elif re.fullmatch(r'[\w.-]+:\d{1,5}', proxy):
                scheme = {"http":"proxy-http", "https":"proxy-https", "socks4":"socks4", "socks5":"socks5"}.get(proto)
                if scheme:
                    out.add(f"{scheme}://{proxy}")
        for v in obj.values():
            walk_json(v, out)
    elif isinstance(obj, list):
        for v in obj:
            walk_json(v, out)

def parse_source(name, url, kind, out, notes):
    try:
        raw = get(url)
        if kind == "json":
            data = json.loads(raw.decode("utf-8-sig"))
            walk_json(data, out)
        else:
            text = raw.decode("utf-8-sig", errors="replace")
            # VPN providers sometimes publish Base64-encoded URI lists.
            if kind == "vpn" and "://" not in text:
                try:
                    decoded = base64.b64decode(re.sub(r'\s+', '', text)).decode("utf-8", "ignore")
                    if "://" in decoded:
                        text = decoded
                except Exception:
                    pass
            for line in text.splitlines():
                u = valid_uri(line)
                if u:
                    out.add(u)
        notes.append(f"{name}: fetched OK")
    except Exception as e:
        notes.append(f"{name}: unavailable ({type(e).__name__})")

def main():
    nodes, notes = set(), []
    for source in SOURCES:
        parse_source(*source, nodes, notes)
    # Sort for stable diffs and avoid duplicate entries.
    header = [
        "# LxBox combined public proxy + VPN subscription",
        "# Generated automatically by GitHub Actions; refresh interval: 30 minutes.",
        "# Only URI-formatted nodes are included. Public nodes are untrusted and may stop working.",
        "# Source status: " + " | ".join(notes),
        ""
    ]
    Path("combined.txt").write_text("\n".join(header + sorted(nodes)) + "\n", encoding="utf-8")
    print(f"Wrote {len(nodes)} unique nodes.")
    print("\n".join(notes))

if __name__ == "__main__":
    main()
