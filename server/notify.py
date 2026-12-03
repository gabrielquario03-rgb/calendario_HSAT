"""Avviso 15 minuti prima: gira su GitHub ogni 5 minuti.
Legge i compiti dal database, e a chi ha preso un post che scade tra 15 minuti
manda una notifica che apre la pagina "programma il post". Niente dati escono dal giro
Firebase -> GitHub -> servizio notifiche del telefono (Apple/Google)."""
import json, os, sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

ROME = ZoneInfo('Europe/Rome')
BASE = 'https://gabrielquario03-rgb.github.io/calendario_HSAT/'
ADMIN = 'heets.alcoltime@gmail.com'
BEFORE = timedelta(minutes=15)
LATE = timedelta(hours=1)  # GitHub a volte parte in ritardo: entro un'ora dalla scadenza si avvisa lo stesso


def deadline(t):
    if not t.get('date') or t.get('fmt') == 'Uscita':
        return None
    h, m = (t.get('time') or '20:00').split(':')
    d = datetime.fromisoformat(t['date'])
    return d.replace(hour=int(h), minute=int(m), tzinfo=ROME)


def due(tasks, now):
    """Compiti da avvisare adesso."""
    out = []
    for t in tasks:
        dl = deadline(t)
        if dl and t.get('status') != 'done' and not t.get('notified15') and dl - BEFORE <= now <= dl + LATE:
            out.append(t)
    return out


def message(t, now):
    mins = round((deadline(t) - now).total_seconds() / 60)
    when = f'tra {mins} min' if mins > 0 else 'adesso'
    what = 'la storia' if t.get('fmt') == 'Storie' else 'il post'
    return {'title': f'Programma {what} · {when}', 'body': t.get('title', ''),
            'url': BASE + '#programma-' + t['id'], 'tag': 'hsat-' + t['id']}


def main():
    sa = os.environ.get('FIREBASE_SA', '').strip()
    vapid = os.environ.get('VAPID_PRIVATE', '').strip()
    if not sa or not vapid:
        print('Segreti mancanti: niente da fare.'); return
    import firebase_admin
    from firebase_admin import credentials, firestore
    from pywebpush import webpush, WebPushException
    firebase_admin.initialize_app(credentials.Certificate(json.loads(sa)))
    db = firestore.client()
    now = datetime.now(ROME)
    tasks = [dict(d.to_dict(), id=d.id) for d in db.collection('tasks').stream()]
    todo = due(tasks, now)
    print(f'{now:%Y-%m-%d %H:%M} · {len(todo)} da avvisare')
    if not todo:
        return
    push = {d.id: d.to_dict() for d in db.collection('push').stream()}
    admin_uids = [u for u, p in push.items() if p.get('email') == ADMIN]
    for t in todo:
        uids = t.get('claimedBy') or admin_uids  # nessuno l'ha preso: avvisa chi gestisce
        payload = json.dumps(message(t, now))
        sent = 0
        for uid in uids:
            subs = (push.get(uid) or {}).get('subs') or {}
            for key, sub in subs.items():
                try:
                    webpush(subscription_info=sub, data=payload, vapid_private_key=vapid,
                            vapid_claims={'sub': 'mailto:' + ADMIN}, ttl=3600)
                    sent += 1
                except WebPushException as e:
                    code = getattr(e.response, 'status_code', None)
                    if code in (404, 410):  # telefono disiscritto: tolgo l'indirizzo
                        db.collection('push').document(uid).update({'subs.' + key: firestore.DELETE_FIELD})
                    print('errore invio', t['id'], code)
        db.collection('tasks').document(t['id']).update({'notified15': True})
        print(t['id'], 'notifiche inviate:', sent)


if __name__ == '__main__':
    sys.exit(main())
