import requests
import json



wayback_cdx = "http://web.archive.org/cdx/search/cdx"
url = f"https://www.pixiv.net/en/artworks/76218989"
r = requests.get(wayback_cdx, params={"url": url, "output":"json"}, timeout=60)
data_temporary = r.json()

print(data_temporary)
with open("dump.txt", "w", encoding="utf-8") as file:
    file.write(str(data_temporary))