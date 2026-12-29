#!/usr/bin/env python3
"""Statyczne strony ćwiczeń dla Google (claude/strona-ruch.md, zadanie A).

Szablonem jest index.html: te same style, karta, pobieranie i okienko „Buy me a reed”.
Uruchomienie: python3 generator_stron.py  (po każdym wpisie w cwiczenia.json).
Każda łatka musi trafić dokładnie raz – po zmianie index.html skrypt zatrzyma się z błędem.
"""
import datetime, html, json, pathlib, re, subprocess, sys

KAT = pathlib.Path(__file__).resolve().parent
ADRES = "https://antonikuzak.com/"
JEZYKI = ["en", "pl", "pt", "es", "it", "fr", "ja"]
HREFLANG = {"pt": "pt-BR"}

# nadtytuł, opis (meta + wstęp), „wszystkie ćwiczenia”, „inne ćwiczenia”
TXT = {
    "en": ("Jazz improvisation exercise", "{t}: a jazz improvisation exercise in all 12 keys. Free sheet music (PDF) for sax, trumpet, clarinet, bass and C instruments, with a backing track.", "All exercises", "More exercises"),
    "pl": ("Ćwiczenie do nauki improwizacji jazzowej", "{t}: ćwiczenie do nauki improwizacji jazzowej we wszystkich 12 tonacjach. Darmowe nuty (PDF) na saksofon, trąbkę, klarnet, bas i instrumenty C oraz podkład.", "Wszystkie ćwiczenia", "Inne ćwiczenia"),
    "pt": ("Exercício de improvisação no jazz", "{t}: exercício de improvisação no jazz nos 12 tons. Partituras grátis (PDF) para sax, trompete, clarinete, baixo e instrumentos em C, com playback.", "Todos os exercícios", "Mais exercícios"),
    "es": ("Ejercicio de improvisación de jazz", "{t}: ejercicio de improvisación de jazz en los 12 tonos. Partituras gratis (PDF) para saxo, trompeta, clarinete, bajo e instrumentos en Do, con pista de acompañamiento.", "Todos los ejercicios", "Más ejercicios"),
    "it": ("Esercizio di improvvisazione jazz", "{t}: esercizio di improvvisazione jazz in tutte le 12 tonalità. Spartiti gratis (PDF) per sax, tromba, clarinetto, basso e strumenti in Do, con base.", "Tutti gli esercizi", "Altri esercizi"),
    "fr": ("Exercice d’improvisation jazz", "{t} : exercice d’improvisation jazz dans les 12 tonalités. Partitions gratuites (PDF) pour saxophone, trompette, clarinette, basse et instruments en ut, avec playback.", "Tous les exercices", "Autres exercices"),
    "ja": ("ジャズ・アドリブ練習", "{t}:全12キーのジャズ・アドリブ練習。サックス、トランペット、クラリネット、ベース、C楽器向けの無料楽譜(PDF)と伴奏音源。", "すべての練習", "ほかの練習"),
}

CSS = """<style>
  .szukajka, body.ad h2.lista-tytul { display: none !important; }
  #lista .card .head h2, #lista .card .head .nr:not(.wczesniej) { display: none; }
  .nad { font-weight: 800; letter-spacing: 2px; text-transform: uppercase; font-size: 13px; color: var(--gold); margin: 0 0 8px; }
  .wroc { display: inline-block; margin: 0 0 16px; color: var(--ink); font-weight: 800; }
  .inne { margin: 30px 0; } .inne a { color: var(--ink); } .inne li { margin: 6px 0; }
  .pre .poster { max-width: 100%; }
</style>
</head>"""

e = lambda s: html.escape(str(s or ""), quote=True)


def raz(tekst, stare, nowe):
    n = tekst.count(stare)
    if n != 1:
        sys.exit(f"index.html się zmienił – łatka trafia {n} razy: {stare[:70]!r}")
    return tekst.replace(stare, nowe)


def slownik(index):
    """Słownik T z index.html (liczy go node)."""
    a, b = index.index("const T = {"), index.index("const KOLEJNOSC")
    js = index[a:b] + "process.stdout.write(JSON.stringify(T))"
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


def url(cid, j):
    return f"{ADRES}cwiczenia/{cid}/" + ("" if j == "en" else f"{j}/")


def karta_statyczna(c, t):
    """Treść widoczna bez skryptu – skrypt z index.html rysuje po chwili pełną kartę."""
    obraz = c.get("nuty") or c.get("poster")
    pdf = c.get("pdf") if isinstance(c.get("pdf"), dict) else {}
    linki = [f'<a href="{e(p)}">{e(t["sheet"])} PDF – {e(k)}</a>' for k, p in pdf.items()]
    if c.get("audio"):
        linki.append(f'<a href="{e(c["audio"])}">{e(t["backing"])}</a>')
    if c.get("reel"):
        linki.append(f'<a href="{e(c["reel"])}">{e(t["watch"])}</a>')
    return (f'<article class="pre"><h2>{e(c["title"])}</h2><p>{e(c.get("progression"))}</p><p>{e(c.get("details"))}</p>'
            + (f'<img class="poster" src="{e(obraz)}" alt="{e(c["title"])} – {e(t["sheet"])}">' if obraz else "")
            + "<ul>" + "".join(f"<li>{x}</li>" for x in linki) + "</ul></article>")


def strona(index, T, c, j, lista):
    t, (nad, opis, wszystkie, inne) = T[j], TXT[j]
    cid, adres = c["id"], url(c["id"], j)
    nr = f'{t["ex"].replace("{n}", str(c["nr"]))} – ' if c.get("nr") else ""
    tytul = f'{c["title"]} – {nad} | Antoni Kuzak'
    opis = opis.format(t=nr + c["title"])
    obraz = ADRES + (c.get("poster") or c.get("nuty") or "ikona-512.png")
    ld = {"@context": "https://schema.org", "@type": "LearningResource", "name": c["title"], "description": opis, "url": adres,
          "image": obraz, "inLanguage": HREFLANG.get(j, j), "isAccessibleForFree": True, "learningResourceType": "exercise",
          "about": "Jazz improvisation", "datePublished": c.get("date"),
          "author": {"@type": "Person", "name": "Antoni Kuzak", "url": ADRES}}
    glowa = (f'<base href="/">\n<title>{e(tytul)}</title>\n<meta name="description" content="{e(opis)}">\n'
             f'<link rel="canonical" href="{adres}">\n'
             + "".join(f'<link rel="alternate" hreflang="{HREFLANG.get(k, k)}" href="{url(cid, k)}">\n' for k in JEZYKI)
             + f'<link rel="alternate" hreflang="x-default" href="{url(cid, "en")}">\n'
             f'<meta property="og:url" content="{adres}">\n<meta property="og:title" content="{e(tytul)}">\n'
             f'<meta property="og:description" content="{e(opis)}">\n<meta property="og:image" content="{e(obraz)}">\n'
             f'<meta name="twitter:card" content="summary_large_image">\n'
             f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>\n')

    s = index
    s = raz(s, '<html lang="en">', f'<html lang="{HREFLANG.get(j, j)}">')
    s = re.sub(r'<title>.*?<link rel="manifest"', lambda _: glowa + '<link rel="manifest"', s, count=1, flags=re.S)
    s = raz(s, "</style>\n</head>", "</style>\n" + CSS)
    # nagłówek: powrót + nazwa ćwiczenia jako h1
    s = re.sub(r'<h1 data-t="h1">.*?</h1>\s*<p class="lead" data-t="lead">.*?</p>',
               lambda _: f'<a class="wroc" href="/">← {e(wszystkie)}</a>\n  <p class="nad">{e(nr)}{e(nad)}</p>\n'
                         f'  <h1>{e(c["title"])}</h1>\n  <p class="lead">{e(opis)}</p>', s, count=1, flags=re.S)
    # sklep pod ćwiczeniem, nie nad nim; pod nim linki do innych ćwiczeń
    sklep = '<section class="sklep" id="sklep" aria-labelledby="sklep-t"></section>'
    s = raz(s, "  " + sklep + "\n", "")
    s = re.sub(r'<main id="lista">.*?</main>', lambda _:
               f'<main id="lista">{karta_statyczna(c, t)}</main>\n  {sklep}\n  <nav class="inne"><h2>{e(inne)}</h2><ul>'
               + "".join(f'<li><a href="{url(x["id"], j)[len(ADRES) - 1:]}">{e(x["title"])}</a></li>' for x in lista if x["id"] != cid)
               + "</ul></nav>", s, count=1, flags=re.S)
    # skrypt: stały język, jedno ćwiczenie
    urls = json.dumps({k: url(cid, k)[len(ADRES) - 1:] for k in JEZYKI})
    s = raz(s, "  let t = T[jezyk];\n", f"  let t = T[jezyk = {json.dumps(j)}];\n")
    s = raz(s, "document.title = t.title;", "")
    s = raz(s, "    jezyk = wybor.value; t = T[jezyk];\n",
            f"    try {{ localStorage.setItem(\"jezyk\", wybor.value); }} catch (e) {{}}\n    location.href = ({urls})[wybor.value]; return;\n")
    s = raz(s, "wszystkie = d.exercises || [];",
            f"wszystkie = (d.exercises || []).filter(c => c.id === {json.dumps(cid)});")
    s = raz(s, "const liczbaCw = () => cwiczenia.filter(c => !c.publish || Date.parse(c.publish) <= Date.now()).length || spis?.cwiczen || 0;",
            f"const liczbaCw = () => {len(lista)};")
    return s


def generuj():
    index = (KAT / "index.html").read_text(encoding="utf-8")
    T = slownik(index)
    teraz = datetime.datetime.now(datetime.timezone.utc)
    lista = [c for c in json.loads((KAT / "cwiczenia.json").read_text(encoding="utf-8"))["exercises"]
             if not c.get("publish") or datetime.datetime.fromisoformat(c["publish"]) <= teraz]
    lista.sort(key=lambda c: -(c.get("nr") or 0))
    mapa = [f"  <url><loc>{ADRES}</loc></url>"]
    for c in lista:
        for j in JEZYKI:
            p = KAT / url(c["id"], j)[len(ADRES):] / "index.html"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(strona(index, T, c, j, lista), encoding="utf-8")
            mapa.append(f"  <url><loc>{url(c['id'], j)}</loc></url>")
    # strona główna: lista linków widoczna bez skryptu (skrypt podmienia ją na karty)
    linki = "".join(f'<li><a href="/{url(c["id"], "en")[len(ADRES):]}">{e(c["title"])}</a></li>' for c in lista)
    nowy = re.sub(r'<main id="lista">.*?</main>', lambda _: '<main id="lista"><p class="empty" data-t="loading">Loading exercises…</p>'
                  f'<nav aria-label="All exercises"><ul>{linki}</ul></nav></main>', index, count=1, flags=re.S)
    if nowy != index:
        (KAT / "index.html").write_text(nowy, encoding="utf-8")
    (KAT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "\n".join(mapa) + "\n</urlset>\n", encoding="utf-8")
    (KAT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {ADRES}sitemap.xml\n", encoding="utf-8")
    print(f"ćwiczeń: {len(lista)}, stron: {len(lista) * len(JEZYKI)}")


if __name__ == "__main__":
    generuj()
