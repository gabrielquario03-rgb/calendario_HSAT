# HSAT · Promemoria

Web app del gruppo HSAT: cosa pubblicare, quando, chi lo fa e le regole da rispettare.
Si apre da un link, si installa sulla schermata Home del telefono e funziona anche offline.

## Cosa c'è dentro

| File | A cosa serve |
| --- | --- |
| `index.html` | Tutta l'app: pagina iniziale, ruoli, linee guida, compiti, calendario |
| `manifest.webmanifest` | Nome, icona e colori quando la installi sul telefono |
| `sw.js` | Fa funzionare l'app offline |
| `icons/` | Icone per Android, iPhone e browser |

## Metterla online con GitHub Pages (gratis)

1. Crea un repository su GitHub, per esempio `hsat-promemoria`, e carica tutti questi file nella cartella principale.
2. Nel repository: **Settings → Pages → Build and deployment → Source: Deploy from a branch**, branch `main`, cartella `/ (root)`. Salva.
3. Dopo un paio di minuti l'app è online a `https://<tuo-utente>.github.io/hsat-promemoria/`.

## Installarla sul telefono

- **Android (Chrome):** apri il link e tocca **Installa l'app** nella pagina iniziale.
- **iPhone (Safari):** apri il link, tocca **Condividi**, poi **Aggiungi alla schermata Home**.

## Aggiornare il piano

I contenuti sono nella lista `ITEMS` dentro `index.html`. Dopo ogni modifica cambia `VERSION` in `sw.js` (per esempio da `hsat-v1` a `hsat-v2`), così i telefoni scaricano la versione nuova.

## Limiti di questa versione

- Le spunte e "Segna come fatto" restano salvate sul singolo telefono. Per condividerle con il gruppo serve un piccolo database gratuito (Firebase o Supabase): è il prossimo passo.
- I calendari condivisi Google arrivano quando HSAT crea i 4 calendari. Intanto ogni evento si aggiunge a Google Calendar con il suo pulsante.
