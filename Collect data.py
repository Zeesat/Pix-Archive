import ast
import json
import requests
from bs4 import BeautifulSoup
import sys

# data = r'{"error":false,"message":"","body":{"works":[{"id":76218989,"title":"-----","illustType":0,"xRestrict":0,"restrict":0,"sl":2,"url":"https:\/\/s.pximg.net\/common\/images\/limit_unknown_360.png","description":"-----","tags":[],"userId":0,"userName":"-----","width":100,"height":100,"pageCount":1,"isBookmarkable":false,"bookmarkData":{"id":"25580133697","private":false},"alt":"----- \/ January 1st, 1970","titleCaptionTranslation":{"workTitle":null,"workCaption":null},"createDate":"1970-01-01T00:00:00+09:00","updateDate":"1970-01-01T00:00:00+09:00","isUnlisted":false,"isMasked":true,"aiType":0,"maskReason":"unknown","visibilityScope":0},{"id":68467691,"title":"-----","illustType":0,"xRestrict":0,"restrict":0,"sl":2,"url":"https:\/\/s.pximg.net\/common\/images\/limit_unknown_360.png","description":"-----","tags":[],"userId":0,"userName":"-----","width":100,"height":100,"pageCount":1,"isBookmarkable":false,"bookmarkData":{"id":"22887679280","private":false},"alt":"----- \/ January 1st, 1970","titleCaptionTranslation":{"workTitle":null,"workCaption":null},"createDate":"1970-01-01T00:00:00+09:00","updateDate":"1970-01-01T00:00:00+09:00","isUnlisted":false,"isMasked":true,"aiType":0,"maskReason":"unknown","visibilityScope":0},{"id":111038665,"title":"-----","illustType":0,"xRestrict":0,"restrict":0,"sl":2,"url":"https:\/\/s.pximg.net\/common\/images\/limit_unknown_360.png","description":"-----","tags":[],"userId":0,"userName":"-----","width":100,"height":100,"pageCount":1,"isBookmarkable":false,"bookmarkData":{"id":"22057047795","private":false},"alt":"----- \/ January 1st, 1970","titleCaptionTranslation":{"workTitle":null,"workCaption":null},"createDate":"1970-01-01T00:00:00+09:00","updateDate":"1970-01-01T00:00:00+09:00","isUnlisted":false,"isMasked":true,"aiType":0,"maskReason":"unknown","visibilityScope":0},{"id":111094266,"title":"-----","illustType":0,"xRestrict":0,"restrict":0,"sl":2,"url":"https:\/\/s.pximg.net\/common\/images\/limit_unknown_360.png","description":"-----","tags":[],"userId":0,"userName":"-----","width":100,"height":100,"pageCount":1,"isBookmarkable":false,"bookmarkData":{"id":"22057044001","private":false},"alt":"----- \/ January 1st, 1970","titleCaptionTranslation":{"workTitle":null,"workCaption":null},"createDate":"1970-01-01T00:00:00+09:00","updateDate":"1970-01-01T00:00:00+09:00","isUnlisted":false,"isMasked":true,"aiType":0,"maskReason":"unknown","visibilityScope":0},{"id":"108412684","title":"\u30d5\u30a1\u30f3\u304b\u3089\u82b1\u675f\u3092\u6e21\u3055\u308c\u308b\u661f\u3061\u3083\u3093","illustType":0,"xRestrict":0,"restrict":0,"sl":2,"url":"https:\/\/i.pximg.net\/c\/250x250_80_a2\/img-master\/img\/2023\/05\/25\/00\/00\/38\/108412684_p0_square1200.jpg","description":"","tags":["\u5d29\u58ca\u30b9\u30bf\u30fc\u30ec\u30a4\u30eb","\u5d29\u58ca:\u30b9\u30bf\u30fc\u30ec\u30a4\u30eb","\u958b\u62d3\u8005(\u30b9\u30bf\u30fc\u30ec\u30a4\u30eb)","\u661f(\u30b9\u30bf\u30fc\u30ec\u30a4\u30eb)","\u30d9\u30ed\u30d6\u30eb\u30b0","\u5d29\u58ca:\u30b9\u30bf\u30fc\u30ec\u30a4\u30eb50000users\u5165\u308a","\u5f8c\u308d\u306e\u5b58\u5728\u611f"],"userId":"1960050","userName":"torino","width":1200,"height":1927,"pageCount":1,"isBookmarkable":true,"bookmarkData":{"id":"21175432300","private":false},"alt":"\u30d5\u30a1\u30f3\u304b\u3089\u82b1\u675f\u3092\u6e21\u3055\u308c\u308b\u661f\u3061\u3083\u3093 \/ May 25th, 2023","titleCaptionTranslation":{"workTitle":null,"workCaption":null},"createDate":"2023-05-25T00:00:38+09:00","updateDate":"2023-05-25T00:00:38+09:00","isUnlisted":false,"isMasked":false,"aiType":1,"visibilityScope":0,"profileImageUrl":"https:\/\/i.pximg.net\/user-profile\/img\/2021\/12\/12\/15\/40\/44\/21877579_5514b0f68fe87b1657a32706948d624d_50.jpg"},{"id":104520330,"title":"-----","illustType":0,"xRestrict":0,"restrict":0,"sl":2,"url":"https:\/\/s.pximg.net\/common\/images\/limit_unknown_360.png","description":"-----","tags":[],"userId":0,"userName":"-----","width":100,"height":100,"pageCount":1,"isBookmarkable":false,"bookmarkData":{"id":"19462791977","private":false},"alt":"----- \/ January 1st, 1970","titleCaptionTranslation":{"workTitle":null,"workCaption":null},"createDate":"1970-01-01T00:00:00+09:00","updateDate":"1970-01-01T00:00:00+09:00","isUnlisted":false,"isMasked":true,"aiType":0,"maskReason":"unknown","visibilityScope":0},{"id":87788787,"title":"-----","illustType":0,"xRestrict":0,"restrict":0,"sl":2,"url":"https:\/\/s.pximg.net\/common\/images\/limit_unknown_360.png","description":"-----","tags":[],"userId":0,"userName":"-----","width":100,"height":100,"pageCount":1,"isBookmarkable":false,"bookmarkData":{"id":"18723485117","private":false},"alt":"----- \/ January 1st, 1970","titleCaptionTranslation":{"workTitle":null,"workCaption":null},"createDate":"1970-01-01T00:00:00+09:00","updateDate":"1970-01-01T00:00:00+09:00","isUnlisted":false,"isMasked":true,"aiType":0,"maskReason":"unknown","visibilityScope":0},{"id":85221321,"title":"-----","illustType":0,"xRestrict":0,"restrict":0,"sl":2,"url":"https:\/\/s.pximg.net\/common\/images\/limit_unknown_360.png","description":"-----","tags":[],"userId":0,"userName":"-----","width":100,"height":100,"pageCount":1,"isBookmarkable":false,"bookmarkData":{"id":"18723482022","private":false},"alt":"----- \/ January 1st, 1970","titleCaptionTranslation":{"workTitle":"rin shima 20180211","workCaption":"shimarin\u003Cbr \/\u003E\u003Ca href=\u0022\/jump.php?https%3A%2F%2Ftwitter.com%2FKohFlag%2Fstatus%2F962369159999897602\u0022 target=\u0022_blank\u0022\u003Ehttps:\/\/twitter.com\/KohFlag\/status\/962369159999897602\u003C\/a\u003E"},"createDate":"1970-01-01T00:00:00+09:00","updateDate":"1970-01-01T00:00:00+09:00","isUnlisted":false,"isMasked":true,"aiType":0,"maskReason":"unknown","visibilityScope":0},{"id":92085974,"title":"-----","illustType":0,"xRestrict":0,"restrict":0,"sl":2,"url":"https:\/\/s.pximg.net\/common\/images\/limit_unknown_360.png","description":"-----","tags":[],"userId":0,"userName":"-----","width":100,"height":100,"pageCount":1,"isBookmarkable":false,"bookmarkData":{"id":"18723472677","private":false},"alt":"----- \/ January 1st, 1970","titleCaptionTranslation":{"workTitle":null,"workCaption":null},"createDate":"1970-01-01T00:00:00+09:00","updateDate":"1970-01-01T00:00:00+09:00","isUnlisted":false,"isMasked":true,"aiType":0,"maskReason":"unknown","visibilityScope":0},{"id":89332044,"title":"-----","illustType":0,"xRestrict":0,"restrict":0,"sl":2,"url":"https:\/\/s.pximg.net\/common\/images\/limit_unknown_360.png","description":"-----","tags":[],"userId":0,"userName":"-----","width":100,"height":100,"pageCount":1,"isBookmarkable":false,"bookmarkData":{"id":"18723472234","private":false},"alt":"----- \/ January 1st, 1970","titleCaptionTranslation":{"workTitle":null,"workCaption":null},"createDate":"1970-01-01T00:00:00+09:00","updateDate":"1970-01-01T00:00:00+09:00","isUnlisted":false,"isMasked":true,"aiType":0,"maskReason":"unknown","visibilityScope":0}],"total":10,"zoneConfig":{"header":{"url":"https:\/\/pixon.ads-pixiv.net\/show?zone_id=header\u0026format=js\u0026s=1\u0026up=0\u0026a=20\u0026ng=w\u0026sl=34\u0026l=en\u0026uri=%2Fajax%2Fuser%2F_PARAM_%2Fillusts%2Fbookmarks\u0026ref=www.pixiv.net\u0026K=c016bda813e56\u0026D=7534b60100634e2a\u0026ab_test_digits_first=4\u0026yuid=OTVYCYA\u0026num=694d4571306"},"footer":{"url":"https:\/\/pixon.ads-pixiv.net\/show?zone_id=footer\u0026format=js\u0026s=1\u0026up=0\u0026a=20\u0026ng=w\u0026sl=34\u0026l=en\u0026uri=%2Fajax%2Fuser%2F_PARAM_%2Fillusts%2Fbookmarks\u0026ref=www.pixiv.net\u0026K=c016bda813e56\u0026D=7534b60100634e2a\u0026ab_test_digits_first=4\u0026yuid=OTVYCYA\u0026num=694d4571678"},"500x500":{"url":"https:\/\/pixon.ads-pixiv.net\/show?zone_id=bigbanner\u0026format=js\u0026s=1\u0026up=0\u0026a=20\u0026ng=w\u0026sl=34\u0026l=en\u0026uri=%2Fajax%2Fuser%2F_PARAM_%2Fillusts%2Fbookmarks\u0026ref=www.pixiv.net\u0026K=c016bda813e56\u0026D=7534b60100634e2a\u0026ab_test_digits_first=4\u0026yuid=OTVYCYA\u0026num=694d4571558"},"t_responsive_320_50":{"url":"https:\/\/pixon.ads-pixiv.net\/show?zone_id=t_responsive_320_50\u0026format=js\u0026s=1\u0026up=0\u0026a=20\u0026ng=w\u0026sl=34\u0026l=en\u0026os=and\u0026uri=%2Fajax%2Fuser%2F_PARAM_%2Fillusts%2Fbookmarks\u0026ref=www.pixiv.net\u0026K=c016bda813e56\u0026D=7534b60100634e2a\u0026ab_test_digits_first=4\u0026yuid=OTVYCYA\u0026num=694d4571929"},"t_responsive_300_250":{"url":"https:\/\/pixon.ads-pixiv.net\/show?zone_id=t_responsive_300_250\u0026format=js\u0026s=1\u0026up=0\u0026a=20\u0026ng=w\u0026sl=34\u0026l=en\u0026os=and\u0026uri=%2Fajax%2Fuser%2F_PARAM_%2Fillusts%2Fbookmarks\u0026ref=www.pixiv.net\u0026K=c016bda813e56\u0026D=7534b60100634e2a\u0026ab_test_digits_first=4\u0026yuid=OTVYCYA\u0026num=694d4571574"},"logo":{"url":"https:\/\/pixon.ads-pixiv.net\/show?zone_id=logo_side\u0026format=js\u0026s=1\u0026up=0\u0026a=20\u0026ng=w\u0026sl=34\u0026l=en\u0026uri=%2Fajax%2Fuser%2F_PARAM_%2Fillusts%2Fbookmarks\u0026ref=www.pixiv.net\u0026K=c016bda813e56\u0026D=7534b60100634e2a\u0026ab_test_digits_first=4\u0026yuid=OTVYCYA\u0026num=694d4571273"},"ad_logo":{"url":"https:\/\/pixon.ads-pixiv.net\/show?zone_id=t_logo_side\u0026format=js\u0026s=1\u0026up=0\u0026a=20\u0026ng=w\u0026sl=34\u0026l=en\u0026os=and\u0026uri=%2Fajax%2Fuser%2F_PARAM_%2Fillusts%2Fbookmarks\u0026ref=www.pixiv.net\u0026K=c016bda813e56\u0026D=7534b60100634e2a\u0026ab_test_digits_first=4\u0026yuid=OTVYCYA\u0026num=694d457167"}},"extraData":{"meta":{"title":"#D - Alle\u0027s Bookmarks - pixiv","description":"pixiv","canonical":"https:\/\/www.pixiv.net\/en\/users\/88121131","ogp":{"description":"","image":"https:\/\/s.pximg.net\/common\/images\/no_profile.png","title":"#D - Alle\u0027s Bookmarks","type":"article"},"twitter":{"description":"","image":"https:\/\/s.pximg.net\/common\/images\/no_profile.png","title":"#D - Alle\u0027s Bookmarks","card":"summary"},"alternateLanguages":{"ja":"https:\/\/www.pixiv.net\/users\/88121131","en":"https:\/\/www.pixiv.net\/en\/users\/88121131"},"descriptionHeader":""}},"lastMonthAllBookmarkCount":{"year":"2025","month":"11","total":0},"yearlyAllBookmarkCount":{"year":"2025","total":60},"bookmarkTags":{"18723472234":["A1.1","D"],"18723472677":["D"],"18723482022":["D"],"18723485117":["D"],"19462791977":["D"],"21175432300":["A1.2","D"],"22057044001":["D"],"22057047795":["D"],"22887679280":["D"],"25580133697":["D"]}}}'
with open("raw.txt", "r", encoding="utf-8") as file:
    data = file.read()

data2 = json.loads(data)

ids = []
for i in data2["body"]["works"]:
    ids.append(i["id"])
    print(str(i["id"]))

wayback = "http://archive.org/wayback/available"
wayback_cdx = "http://web.archive.org/cdx/search/cdx"
wayback_urls = []


def cdx_get_snapshot(url):
    r = requests.get(wayback_cdx, params={"url": url, "output":"json"}, timeout=60)
    data_temporary = r.json()
    data = {'url': f'{url}', 'archived_snapshots': {'closest': {'status': '2', 'available': False, 'url': f'https://web.archive.org/web/{url}', 'timestamp': '0'}}}
    for result in data_temporary[1:]:
        if result[4] == 200: #Status Code
            wayback_url = f"http://web.archive.org/web/{result[1]}/{result[2]}"
            data = {'url': f'{url}', 'archived_snapshots': {'closest': {'status': int(result[4]), 'available': True, 'url': f'{wayback_url}', 'timestamp': int(result[1])}}}
            break
    return data

def get_snapshot():
    for id in ids:
        url = f"https://www.pixiv.net/en/artworks/{id}"
        try:
            r = requests.get(wayback, params={"url": url}, timeout=30)
            data = r.json()
            if not data.get("archived_snapshots",{}).get("closest",{}).get("available"):
                data = cdx_get_snapshot(url)
                
            wayback_urls.append([data, id])
        except:
            data = {'url': f'https://www.pixiv.net/en/artworks/{id}', 'archived_snapshots': {'closest': {'status': '1', 'available': False, 'url': f'https://web.archive.org/web/{url}', 'timestamp': '0'}}}
            wayback_urls.append([data, id])

img_master = [
]
def cek_wayback():
    for index, snapshot in enumerate(wayback_urls):
        id = snapshot[1]
        snapshot = snapshot[0]
        pagecount = 0
        try:
            url = snapshot["archived_snapshots"]["closest"]["url"]
            print(url)
            r = requests.get(url, timeout=30).text
            soup = BeautifulSoup(r, "html.parser")

            try:
                meta = json.loads(soup.find("meta", id="meta-preload-data")["content"])
                img = meta["illust"][str(id)]["urls"]["original"]
                img2 = meta["illust"][str(id)]["urls"]["regular"]
                pagecount = meta["illust"][str(id)]["pageCount"]
                try:
                    r_img = requests.get(wayback, params={"url": img}, timeout=30)
                    url_img = r_img.json()
                    if url_img.get("archived_snapshots",{}).get("closest",{}).get("available"):
                        img_master.append([ids[index], url_img["archived_snapshots"]["closest"]["url"], pagecount, True, "Original"])
                    else:
                        r_img = requests.get(wayback, params={"url": img2}, timeout=30)
                        url_img = r_img.json()
                        if url_img.get("archived_snapshots",{}).get("closest",{}).get("available"):
                            img_master.append([ids[index], url_img["archived_snapshots"]["closest"]["url"], pagecount, True, "Regular"])
                        else:
                            img_master.append([ids[index], img, pagecount, False, "No Origin/Regular"])
                            img3 = meta["illust"][str(id)]["urls"]["small"]
                            img4 = meta["illust"][str(id)]["urls"]["thumb"]
                            img5 = meta["illust"][str(id)]["urls"]["mini"]
                            with open(f"{id}.txt", "w", encoding="utf-8") as file:
                                file.write(f"{img} \n {img2} \n {img3} \n {img4} \n {img5}")
                except:
                        img_master.append([ids[index], img, pagecount, False, "Error img request"]) 
            except Exception as e1:
                    img_master.append([ids[index], None, pagecount, False, f"Error meta content - {e1}"])               

            # with open(f"data{index}.txt", "w", encoding="utf-8") as file:
            #     file.write(str(img["href"]))
        except Exception as e1:
            try:
                url = snapshot["archived_snapshots"]["closest"]["url"]
                r = requests.get(url, timeout=30).text
                soup = BeautifulSoup(r, "html.parser")

                print(url)

                with open(f"soup_error_{index}.txt", "w", encoding="utf-8") as file:
                    file.write(str(soup))
                img_master.append([ids[index], None, pagecount, False, f"No Snapshot 1 - {e1}"])
            except Exception as e2:
                with open(f"snapshot_error_{index}.txt", "w", encoding="utf-8") as file:
                    file.write(str(snapshot))               
                img_master.append([ids[index], None, pagecount, False, f"No Snapshot 2 - {e1} and {e2}"])
    print(img_master)
    with open(f"data.txt", "w", encoding="utf-8") as file:
        file.write(str(img_master))
    for item in img_master:
        with open(f"data_read.txt", "a", encoding="utf-8") as file:
          file.write(f"{item[0]} - {item[1]} - {item[2]} - {item[3]} - {item[4]} \n")
    


get_snapshot()
print(wayback_urls)

cek_wayback()
