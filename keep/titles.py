"""Fetch the title of a web page."""
import html, re, urllib.request

def page_title(url):
    if not re.match(r"https?://", url, re.I):
        return ""
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=6) as response:
            text = response.read(300_000).decode("utf-8", "replace")
        found = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
        title = " ".join(html.unescape(found[1]).split()) if found else ""
        return "" if "just a moment" in title.lower() else title
    except Exception:
        return ""
