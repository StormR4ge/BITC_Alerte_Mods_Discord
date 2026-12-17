#!/usr/bin/env python3
"""BanditsInTheCastle - alerte Discord quand un mod du Workshop est mis a jour.

Tourne toutes les 15 min dans GitHub Actions. Lit config.json, demande a Steam la date de
derniere mise a jour de chaque mod, compare avec etat.json et poste dans Discord ce qui a change.
Le lien du webhook vient du secret GitHub DISCORD_WEBHOOK (jamais dans un fichier).
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

API = "https://api.steampowered.com/ISteamRemoteStorage/"
ICI = os.path.dirname(os.path.abspath(__file__))
ETAT = os.path.join(ICI, "etat.json")


def steam(methode, champs):
    data = urllib.parse.urlencode(champs).encode()
    req = urllib.request.Request(API + methode + "/v1/", data=data, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["response"]


def ids_de_la_collection(collection_id):
    rep = steam("GetCollectionDetails", {"collectioncount": 1, "publishedfileids[0]": collection_id})
    enfants = rep["collectiondetails"][0].get("children", [])
    return [e["publishedfileid"] for e in enfants]


def details(ids):
    res = []
    for i in range(0, len(ids), 100):
        lot = ids[i:i + 100]
        champs = {"itemcount": len(lot)}
        for n, mid in enumerate(lot):
            champs["publishedfileids[%d]" % n] = mid
        res += steam("GetPublishedFileDetails", champs).get("publishedfiledetails", [])
    return res


def poster(webhook, embeds, contenu=""):
    # Discord : 10 embeds maximum par message
    for i in range(0, len(embeds), 10):
        corps = {"username": "Mises a jour des mods", "embeds": embeds[i:i + 10]}
        if contenu and i == 0:
            corps["content"] = contenu
        req = urllib.request.Request(webhook, data=json.dumps(corps).encode(),
                                     headers={"Content-Type": "application/json",
                                              "User-Agent": "BITC-WorkshopBot"}, method="POST")
        urllib.request.urlopen(req, timeout=30).read()
        time.sleep(1)


def main():
    cfg = json.load(open(os.path.join(ICI, "config.json"), encoding="utf-8"))
    webhook = os.environ.get("DISCORD_WEBHOOK", "").strip()

    ids = [str(m) for m in cfg.get("mods", []) if str(m).strip()]
    if str(cfg.get("collection", "")).strip():
        ids += ids_de_la_collection(str(cfg["collection"]).strip())
    ids = list(dict.fromkeys(ids))
    if not ids:
        sys.exit("Aucun mod dans config.json (mods ou collection).")

    try:
        etat = json.load(open(ETAT, encoding="utf-8"))
    except (OSError, ValueError):
        etat = {}
    premier_passage = not etat

    nouveaux, embeds, mon_mod_maj = {}, [], False
    for d in details(ids):
        mid = str(d.get("publishedfileid"))
        if d.get("result") != 1:
            print("Mod %s introuvable ou prive (code %s)" % (mid, d.get("result")))
            continue
        maj = int(d.get("time_updated", 0))
        titre = d.get("title", mid)
        nouveaux[mid] = {"titre": titre, "maj": maj}
        avant = etat.get(mid, {}).get("maj")
        if premier_passage or avant is None or maj <= avant:
            continue
        est_le_mien = mid == str(cfg.get("mon_mod", "")).strip()
        mon_mod_maj = mon_mod_maj or est_le_mien
        e = {
            "title": ("⭐ " if est_le_mien else "🔄 ") + titre,
            "url": "https://steamcommunity.com/sharedfiles/filedetails/changelog/" + mid,
            "description": cfg.get("message", "Mod mis a jour : relancez le launcher avant de vous connecter."),
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(maj)),
            "color": 0xE0A020 if est_le_mien else 0x3B88C3,
        }
        if d.get("preview_url"):
            e["thumbnail"] = {"url": d["preview_url"]}
        embeds.append(e)

    if premier_passage:
        print("Premier passage : %d mods enregistres, aucun message envoye." % len(nouveaux))
    elif embeds:
        print("%d mod(s) mis a jour" % len(embeds))
        if not webhook:
            sys.exit("Secret DISCORD_WEBHOOK absent : impossible de poster.")
        contenu = cfg.get("mention_si_mon_mod", "") if mon_mod_maj else cfg.get("mention", "")
        poster(webhook, embeds, contenu)
    else:
        print("Rien de nouveau (%d mods verifies)." % len(nouveaux))

    # on garde aussi les mods qu'on n'a pas pu lire cette fois
    for mid, v in etat.items():
        nouveaux.setdefault(mid, v)
    json.dump(nouveaux, open(ETAT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
