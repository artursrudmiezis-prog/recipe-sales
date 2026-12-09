# Atskaites interfeiss – veidne

"Recipe Secondary Sales" atskaites interfeiss bez datiem, lai to varētu izmantot citām pārdošanas atskaitēm.

- `template.html` – viss interfeiss (HTML/CSS/JS); dati tiek ielikti vietā `__DATA__` kā base64(gzip(JSON)).
- `novads.py` – `python3 novads.py data.json` pievieno katram klientam `nv` (novads pēc adreses). Ja `nv` nav, novadu filtrs un karte "Novadi" netiek rādīti.
- `build.py` – `python3 build.py data.json index.html --pwa` uzbūvē gatavu lapu.
- Lietotnes faili (manifest, sw.js, ikonas) ir repozitorija saknē; jaunai atskaitei nokopē tos, nomaini nosaukumu manifest.webmanifest un keša vārdu sw.js.

Kas jāpielāgo jaunai atskaitei (template.html):
- `REG` / `RORD` – reģioni; `MAN` / `MAN_S` un `['RFF','SIL']` – augšējā filtra grupas (ražotāji/zīmoli/pārstāvji).
- Teksti "aptieka/aptiekas" – klientu nosaukums; virsraksts un `<title>`.
- Krāsas `--rff`, `--sil` – grupu krāsas.
