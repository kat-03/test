# L×Box live subscription builder

This package builds `combined.txt`, a URI-per-line subscription suitable for L×Box.
It combines public proxy feeds that publish parseable URI/JSON records and selected
universal VPN URI subscriptions from the Igareck GitLab project.

## One-time setup

1. Create a **private or public** GitHub repository.
2. Upload the contents of this ZIP to the repository root (including `.github/`).
3. Open **Actions** and enable workflows if GitHub asks.
4. Run **Refresh LxBox subscription** once manually.
5. After the first successful run, open `combined.txt` and choose **Raw**.
6. Copy that raw URL into L×Box → Servers → add subscription.

The workflow refreshes twice an hour. L×Box then downloads the latest generated file
according to its own subscription update interval.

## Notes / limitations

- A single live URL cannot be hosted from this chat. The GitHub repository is the
  user's hosting location; the included workflow publishes the combined feed there.
- Feeds that expose only bare `IP:PORT` without a protocol label cannot safely be
  converted into a proxy URI. The builder skips those rather than guessing.
- Proxmint and Proxio are not hard-coded as feeds because their public pages/API
  require protocol-aware retrieval and, for Proxio's developer API, an API key.
  Their current web lists can be used separately, but scraping a changing website
  would be brittle.
- The VPN sources may contain different routing profiles (BLACK/WHITE lists).
  Importing all of them together can create duplicate or conflicting alternatives.
- Public proxies/VPN nodes are operated by unknown third parties. Do not use them
  for banking, passwords, personal accounts or sensitive traffic.

## Included sources

- hproxy-com/free-proxy-list
- monosans/proxy-list
- FusionProxies/free-proxy-list
- MADEVAL/free-proxy-list
- maximilianfeix/free-proxy-list
- Dahono-com/free-proxy-list
- igareck/vpn-configs-for-russia (selected universal URI feeds)
