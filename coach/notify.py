#!/usr/bin/env python3
"""Envoie une notification push quand data.json contient une nouvelle analyse.

Lancé par .github/workflows/notify.yml. Secrets lus dans l'environnement :
  VAPID_PRIVATE_KEY  clé privée VAPID (base64url)
  PUSH_SUBSCRIPTION  abonnement copié depuis la webapp (un objet ou une liste)
Usage : notify.py [--test]
"""
import json, os, subprocess, sys, time, urllib.request

SITE = "https://michelvermeulen.github.io/coaching-trail/"


def analysis(ref):
    try:
        raw = subprocess.run(["git", "show", f"{ref}:data.json"], capture_output=True, text=True, check=True).stdout
        return json.loads(raw).get("analysis") or {}
    except Exception:
        return {}


def wait_for_site(aid, limit=480):
    """Attend que GitHub Pages serve la nouvelle analyse (le déploiement prend 1 à 3 min)."""
    t0 = time.time()
    while time.time() - t0 < limit:
        try:
            with urllib.request.urlopen(f"{SITE}data.json?t={int(time.time())}", timeout=20) as r:
                if (json.load(r).get("analysis") or {}).get("id") == aid:
                    print("Site à jour.")
                    return
        except Exception as e:
            print("Site pas encore prêt :", e)
        time.sleep(20)
    print("Le site n'a pas été mis à jour à temps, envoi quand même.")


def main():
    test = "--test" in sys.argv
    key = os.environ.get("VAPID_PRIVATE_KEY", "").strip()
    subs_raw = os.environ.get("PUSH_SUBSCRIPTION", "").strip()
    if not key or not subs_raw:
        print("Secrets VAPID_PRIVATE_KEY ou PUSH_SUBSCRIPTION absents : rien à envoyer.")
        return
    subs = json.loads(subs_raw)
    subs = subs if isinstance(subs, list) else [subs]

    new = analysis("HEAD")
    if test:
        payload = {"title": "Notifications activées", "body": "Tu seras prévenu à chaque nouvelle analyse.", "url": "./", "tag": "test"}
    else:
        if not new.get("id") or new.get("id") == analysis("HEAD^").get("id"):
            print("Pas de nouvelle analyse : pas de notification.")
            return
        wait_for_site(new["id"])
        payload = {"title": "Nouvelle analyse prête", "body": new.get("title", ""), "url": "./#analyse", "tag": "analyse"}

    from pywebpush import webpush, WebPushException
    ok = 0
    for s in subs:
        try:
            webpush(s, json.dumps(payload, ensure_ascii=False), vapid_private_key=key,
                    vapid_claims={"sub": "https://michelvermeulen.github.io"}, ttl=12 * 3600)
            ok += 1
        except WebPushException as e:
            code = getattr(e.response, "status_code", None)
            if code in (404, 410):
                print("Abonnement expiré : réactive les notifications dans la webapp et mets à jour PUSH_SUBSCRIPTION.")
            else:
                print("Échec de l'envoi :", e)
    print(f"{ok}/{len(subs)} notification(s) envoyée(s).")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
