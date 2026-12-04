"""4.12.2026 (Bartosz): tabliczki NIEKIERUNKOWE – oznaczenie samego miejsca (bez strzałki), np. torfowiska, źródła, łąki.
Geometria 1:1 z generatorem V23 („Tabliczka miejsca – bez strzałki”, funkcja placeSvg).
Stawiane tylko tam, gdzie miejsce nie ma jeszcze żadnej tablicy – do sprawdzenia w terenie.
Wynik: ../out/tabliczki_miejsc/{svg,png}/…, wykaz CSV i PDF A4 „Tabliczki oznaczające miejsca”.
Użycie: python3 tabliczki_miejsc.py signs_prop.json ../generator/generator_drogowskazow.html ../out"""
import json, re, sys, os, csv, math, subprocess
from xml.sax.saxutils import escape
from fontTools.ttLib import TTFont

SIGNS, GEN, O = sys.argv[1:4]
html = open(GEN, encoding="utf-8").read()
ICONS = json.loads(re.search(r"const ICONS=(\{.*?\});", html, re.S).group(1))
PALETTE = dict(re.findall(r"(\w+):'(#[0-9A-Fa-f]{6})'", re.search(r"const PALETTE=\{(.*?)\};", html).group(1)))
FAM = re.search(r"const fontFamily='([^']+)'", html).group(1)
PM_TEXT = "#3b4740"
_f = TTFont("../fonts/FiraSansCondensed-SemiBold.ttf"); _cmap = _f.getBestCmap(); _hm = _f["hmtx"]; _upm = _f["head"].unitsPerEm
def measure(t, fs): return sum(_hm[_cmap.get(ord(c), _cmap[ord("?")])][0] for c in t) / _upm * fs

def place_svg(o):
    """Ta sama geometria co placeSvg() w generatorze V23."""
    H, prim, rr = o["H"], PALETTE.get(o["cat"], PALETTE["green"]), o.get("plate", "roundrect") == "roundrect"
    ic = (96 if H == 200 else 140) if o.get("icon", "none") != "none" else 0
    ix, iy = 44, (H - ic) / 2
    x0 = ix + ic + 30 if ic else 44
    names = [t.strip() for t in (o.get("n1", ""), o.get("n2", "")) if t and t.strip()]; sub = (o.get("sub") or "").strip()
    W = o.get("W")
    if not W:   # „dopasowana do napisu”: treść + marginesy, w górę do 50 mm, 400–1100 mm (jak w generatorze V23)
        f0 = (46 if H == 200 else 58) if len(names) > 1 else (60 if H == 200 else 72); s0 = 28 if H == 200 else 34
        tw = max([measure(t, f0) for t in names] + [measure(sub, s0) if sub else 0])
        W = min(1100, max(400, math.ceil((x0 + tw + 44) / 50) * 50))
    avail = W - 17 - 28 - x0
    fs = (46 if H == 200 else 58) if len(names) > 1 else (60 if H == 200 else 72)
    while fs > 30 and max(measure(t, fs) for t in names) > avail: fs -= 1
    ss = 28 if H == 200 else 34
    while sub and ss > 18 and measure(sub, ss) > avail: ss -= 1
    lh = fs * 1.12; total = len(names) * lh + (10 + ss * 1.15 if sub else 0); y = (H - total) / 2
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">',
           f'<rect x="1.25" y="1.25" width="{W - 2.5}" height="{H - 2.5}" rx="{24 if rr else 1}" fill="white" stroke="#B8C1C7" stroke-width="2.5"/>',
           f'<rect x="7" y="7" width="{W - 14}" height="{H - 14}" rx="{20 if rr else 4}" fill="{prim}"/>',
           f'<rect x="17" y="17" width="{W - 34}" height="{H - 34}" rx="{14 if rr else 4}" fill="white"/>']
    if ic:
        out.append(f'<g id="piktogram" data-icon="{o["icon"]}" fill="none" stroke="{prim}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
                   f'transform="translate({ix} {iy:g}) scale({ic / 24:.5f})">{ICONS[o["icon"]]}</g>')
    for t in names:
        out.append(f'<text x="{x0}" y="{y + fs * 0.82:.2f}" font-size="{fs}" font-family="{FAM}" font-weight="600" fill="{prim}">{escape(t)}</text>'); y += lh
    if sub:
        y += 10; out.append(f'<text x="{x0}" y="{y + ss * 0.82:.2f}" font-size="{ss}" font-family="{FAM}" font-weight="600" fill="{PM_TEXT}">{escape(sub)}</text>')
    return "".join(out) + "</svg>"

# miejsca do oznaczenia (klucz = napis z directions.py PRZYRODA); rezerwat Góra Grojec i ścieżka „Szlakiem Kropli Wody” mają już własne tablice
MIEJSCA = {
    "Torfowisko": dict(n1="Torfowisko", n2="w Strzebiniu", sub="miejsce cenne przyrodniczo", uw="status ochrony (użytek ekologiczny?) do potwierdzenia w gminie / RDOŚ"),
    "Łąka Trzcionka": dict(n1="Łąka Trzcionka", n2="", sub="użytek ekologiczny", uw="użytek ekologiczny wg danych OSM – do potwierdzenia"),
    "Łąka trzęślicowa": dict(n1="Łąka trzęślicowa", n2="w Kaletach", sub="użytek ekologiczny", uw="użytek ekologiczny wg danych OSM – do potwierdzenia; teren Kalet"),
    "Źródło Liswarty": dict(n1="Źródło Liswarty", n2="", sub="", uw="przy Szlaku Liswarciańskim – sprawdzić, czy nie ma już tablicy"),
}
D = json.load(open(SIGNS))
OUT = f"{O}/tabliczki_miejsc"; os.makedirs(f"{OUT}/svg", exist_ok=True); os.makedirs(f"{OUT}/png", exist_ok=True)
slug = lambda t: re.sub(r"[^0-9A-Za-z]+", "_", t.translate(str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ"))).strip("_")
rows = []
for i, p in enumerate([p for p in D.get("przyroda", []) if p["name"] in MIEJSCA], 1):
    m = MIEJSCA[p["name"]]; o = dict(W=None, H=200, cat="green", plate="roundrect", icon="tree", **{k: m[k] for k in ("n1", "n2", "sub")})
    nm = f"M{i:02d}_{slug(m['n1'] + ' ' + m['n2'])}"
    open(f"{OUT}/svg/{nm}.svg", "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n' + place_svg(o))
    subprocess.run(["rsvg-convert", "-w", "1600", f"{OUT}/svg/{nm}.svg", "-o", f"{OUT}/png/{nm}.png"], check=True)
    Wmm = int(re.search(r'viewBox="0 0 (\d+)', place_svg(o)).group(1))
    rows.append(dict(nr=f"M{i}", plik=nm, wymiar=f"{Wmm} × 200 mm", nazwa=(m["n1"] + " " + m["n2"]).strip(), podpis=m["sub"], lat=p["lat"], lon=p["lon"],
                     slupki=", ".join(map(str, p["posts"])), uwagi=m["uw"]))
with open(f"{OUT}/wykaz_tabliczek_miejsc.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh, delimiter=";"); w.writerow(["Nr", "Plik", "Wymiar", "Napis", "Podpis", "Szer. geogr.", "Dł. geogr.", "Drogowskazy do miejsca na słupkach", "Uwagi"])
    for r in rows: w.writerow([r["nr"], r["plik"], r["wymiar"], r["nazwa"], r["podpis"], r["lat"], r["lon"], r["slupki"], r["uwagi"]])
json.dump(rows, open(f"{OUT}/manifest.json", "w"), ensure_ascii=False, indent=1)

# PDF A4: wykaz tabliczek miejsc (do pełnej wersji projektu i do pobrania)
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import ParagraphStyle
for w_ in ("Regular", "SemiBold", "Bold"): pdfmetrics.registerFont(RLFont(f"Inter-{w_}", f"../fonts/Inter-{w_}.ttf"))
INK = colors.HexColor("#111111")
H1 = ParagraphStyle("h1", fontName="Inter-Bold", fontSize=18, leading=22, textColor=INK, spaceAfter=4)
P = ParagraphStyle("p", fontName="Inter-Regular", fontSize=9.6, leading=13.4, textColor=INK, spaceAfter=6)
S = ParagraphStyle("s", fontName="Inter-Regular", fontSize=8.6, leading=11.5, textColor=colors.HexColor("#444444"))
B = ParagraphStyle("b", fontName="Inter-Bold", fontSize=10.5, leading=13.5, textColor=INK)
doc = SimpleDocTemplate(f"{O}/tabliczki_miejsc.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                        title="Tabliczki oznaczające miejsca – HUB rowerowy Strzebiń", author="Bartosz")
st = [Paragraph("Tabliczki oznaczające miejsca (bez strzałki)", H1),
      Paragraph("Oprócz drogowskazów projekt proponuje proste tabliczki z nazwą samego miejsca przyrodniczego, do których prowadzą drogowskazy. "
                "Stawiamy je tylko tam, gdzie miejsce nie ma jeszcze żadnej tablicy – do sprawdzenia w terenie. Wysokość 200 mm, szerokość dopasowana do napisu, ten sam materiał, "
                "kolor i krój co drogowskazy (zielony – przyroda i szlaki), montaż na osobnym słupku przy wejściu lub dojeździe. "
                "Wzór można zmienić w generatorze tabliczek (sekcja „Tabliczka miejsca – bez strzałki”).", P), Spacer(1, 4)]
SK = 120 * mm / 800   # jedna skala dla wszystkich – widać różnice szerokości
for r in rows:
    Wr = int(r["wymiar"].split()[0]); Wimg = 120 * mm
    st.append(Table([[Image(f"{OUT}/png/{r['plik']}.png", width=Wr * SK, height=200 * SK, hAlign="LEFT"),
                      [Paragraph(f"{r['nr']} · {escape(r['nazwa'])}", B),
                       Paragraph(f"Wymiar: {r['wymiar']} · drogowskazy do miejsca: słupki {r['slupki']}", S),
                       Paragraph(f"GPS: {r['lat']:.5f}, {r['lon']:.5f}", S),
                       Paragraph(escape(r["uwagi"]), S)]]],
                    colWidths=[Wimg + 4 * mm, A4[0] - 36 * mm - Wimg - 4 * mm],
                    style=[("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
                           ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc"))]))
doc.build(st)
print(f"tabliczki miejsc: {len(rows)} szt. → {OUT}, {O}/tabliczki_miejsc.pdf")
