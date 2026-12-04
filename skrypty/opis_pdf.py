"""Jeden PDF dla Sołtys: opis projektu + kosztorys + mapy + katalog."""
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, CondPageBreak)
from reportlab.lib.styles import ParagraphStyle
from pypdf import PdfReader, PdfWriter

S = ".."
O = "../out"
import os as _os; _os.makedirs(f"{O}/_tmp", exist_ok=True)
for w in ("Regular", "SemiBold", "Bold"):
    pdfmetrics.registerFont(TTFont(f"Inter-{w}", f"{S}/fonts/Inter-{w}.ttf"))
from reportlab.lib.fonts import addMapping
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("Inter-Regular", normal="Inter-Regular", bold="Inter-Bold", italic="Inter-Regular", boldItalic="Inter-Bold")
GREEN, GOLD, MUTED, INK = colors.HexColor("#1d3b30"), colors.HexColor("#c99a1e"), colors.HexColor("#5b6b62"), colors.HexColor("#24302b")

base = dict(fontName="Inter-Regular", fontSize=9.6, leading=13.6, textColor=INK)
P = ParagraphStyle("p", **base, spaceAfter=5)
LEAD = ParagraphStyle("lead", **{**base, "fontSize": 11.2, "leading": 15.5}, spaceAfter=8)
H1 = ParagraphStyle("h1", fontName="Inter-Bold", fontSize=25, leading=29, textColor=GREEN, spaceAfter=4)
KICK = ParagraphStyle("k", fontName="Inter-SemiBold", fontSize=9, leading=12, textColor=GOLD, spaceAfter=3)
H2 = ParagraphStyle("h2", fontName="Inter-Bold", fontSize=13.5, leading=17, textColor=GREEN, spaceBefore=10, spaceAfter=5, keepWithNext=1)
BUL = ParagraphStyle("b", **base, leftIndent=11, bulletIndent=1, spaceAfter=2.5)
SMALL = ParagraphStyle("s", **{**base, "fontSize": 8, "leading": 10.5, "textColor": MUTED})
CELL = ParagraphStyle("c", **{**base, "fontSize": 8.4, "leading": 10.6})
CELLB = ParagraphStyle("cb", **{**base, "fontName": "Inter-SemiBold", "fontSize": 8.4, "leading": 10.6})
HEAD = ParagraphStyle("hd", **{**base, "fontName": "Inter-SemiBold", "fontSize": 8.2, "leading": 10.2, "textColor": INK})
# 19.11.2026: wersja przyjazna do druku – jasne tła ramek i nagłówków tabel zamiast ciemnej zieleni
LIGHT, LIGHT2 = colors.HexColor("#eaf2e6"), colors.HexColor("#fbf3df")
def jasna(t, bg=None, kreska=None):
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg or LIGHT), ("LINEBEFORE", (0, 0), (0, -1), 3, kreska or GREEN)]))
    return t

def bullets(items): return [Paragraph(t, BUL, bulletText="•") for t in items]
def table(rows, widths, bold_rows=(), stripe=True):
    data = [[Paragraph(c, HEAD) for c in rows[0]]] + [[Paragraph(c, CELLB if i in bold_rows else CELL) for c in r] for i, r in enumerate(rows[1:], 1)]
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dde8d8")), ("LINEBELOW", (0, 0), (-1, 0), 1, GREEN), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("LINEBELOW", (0, 1), (-1, -1), 0.4, colors.HexColor("#d9ddd6")),
          ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    for i in bold_rows: st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#eef2ea")))
    t.setStyle(TableStyle(st)); return t

def footer(c, d):
    c.saveState(); c.setFont("Inter-Regular", 7.5); c.setFillColor(MUTED)
    c.drawString(18 * mm, 10 * mm, "Sołectwo Strzebiń jako HUB rowerowy – projekt oznakowania · propozycja do dyskusji · listopad 2026")
    c.drawRightString(A4[0] - 18 * mm, 10 * mm, str(d.page)); c.restoreState()

doc = BaseDocTemplate(f"{O}/_tmp/opis.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=17 * mm,
                      title="Sołectwo Strzebiń jako HUB rowerowy – projekt", author="Bartosz")
doc.addPageTemplates([PageTemplate(frames=[Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")], onPage=footer)])
W = doc.width

# --- liczby i kosztorys liczone z danych ---
import json
DP = json.load(open("signs_prop.json")); MF = json.load(open(f"{O}/tabliczki/manifest.json"))
import csv as _csv
NKROP = sum(1 for r in list(_csv.reader(open(f"{O}/kropki_tras_wykaz.csv", encoding="utf-8-sig"), delimiter=";"))[1:] for _ in r[6].split(","))
NKT = len({(r[0], r[1]) for r in list(_csv.reader(open(f"{O}/kropki_tras_wykaz.csv", encoding="utf-8-sig"), delimiter=";"))[1:]})
NPASK = sum(int(r[2]) for r in list(_csv.reader(open(f"{O}/wykaz_paskow.csv", encoding="utf-8-sig"), delimiter=";"))[1:])
TR_all = json.load(open(f"{O}/drogowskazy_trasy.json"))
TR = [r for r in TR_all if not r.get("alt")]; TR1A = next((r for r in TR_all if r.get("alt")), None)
np_ = lambda p: len(MF.get(str(p["nr"]), []))
needpole = lambda p: p["pole"] == "nowy" or (p["pole"] == "opcjonalny" and not p.get("slup_jest"))
core = [p for p in DP["posts"] if p["pole"] != "opcjonalny"]
c_ex = [p for p in core if p["pole"] == "istniejący"]; c_new = [p for p in core if p["pole"] == "nowy"]
o_gm = [p for p in DP["posts"] if p["pole"] == "opcjonalny" and p["who"] == "gmina"]
o_K = [p for p in DP["posts"] if p["pole"] == "opcjonalny" and p["who"] == "nadl_K"]
o_B = [p for p in DP["posts"] if p["pole"] == "opcjonalny" and p["who"] == "nadl_B"]
nowe = lambda n: "nowe" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else "nowych"
VAR = [(70, 110), (110, 160), (140, 200)]
def cost(ps):
    n = sum(np_(p) for p in ps); poles = sum(needpole(p) for p in ps)
    return n, poles, [(poles * 280 + n * 30 + n * a, poles * 280 + n * 30 + n * b) for a, b in VAR]
f1 = lambda v: f"{v / 1000:.1f}".replace(".", ",")
rng = lambda ab: f"{f1(ab[0])}–{f1(ab[1])} tys. zł"
def add_(*cs): return [(sum(c[2][i][0] for c in cs), sum(c[2][i][1] for c in cs)) for i in range(3)]
K1, K2, KG, KK, KB = cost(c_ex), cost(c_new), cost(o_gm), cost(o_K), cost(o_B)
NPOST = len(DP["posts"]); NPL = sum(np_(p) for p in DP["posts"]); NCORE = sum(np_(p) for p in core)
NOPT = NPOST - len(core); NFOR = len(o_K) + len(o_B); NGEX = sum(1 for p in o_gm if p.get("slup_jest"))
NNEW = sum(needpole(p) for p in DP["posts"])
st = []
st += [Paragraph("SOŁECTWO STRZEBIŃ · GMINA KOSZĘCIN", KICK), Paragraph("Sołectwo Strzebiń jako HUB rowerowy", H1),
       Paragraph("Projekt oznakowania tras rowerowych wokół Strzebinia – opis, kosztorys i uzasadnienie", ParagraphStyle("sub", **{**base, "fontSize": 11.5, "leading": 15, "textColor": MUTED}, spaceAfter=10))]
R1 = {k for k in TR[0]["seq"] if isinstance(k, int)}
r1_opt = [p for p in DP["posts"] if p["nr"] in R1 and p["pole"] == "opcjonalny"]
r1_ex = [p for p in r1_opt if p.get("slup_jest")]; r1_las = [p for p in r1_opt if not p.get("slup_jest")]
K1 = cost(c_ex + r1_ex); KD = cost(r1_las)
o_gm = [p for p in o_gm if p["nr"] not in R1]; o_K = [p for p in o_K if p["nr"] not in R1]; o_B = [p for p in o_B if p["nr"] not in R1]
KG, KK, KB = cost(o_gm), cost(o_K), cost(o_B)
e1 = core + r1_opt; NE1 = sum(np_(p) for p in e1); NOPT = NPOST - len(e1); NFOR = len(o_K) + len(o_B); NGEX = sum(1 for p in o_gm if p.get("slup_jest"))
E1 = add_(K1, K2, KD); E2 = add_(KG, KK, KB); ALL = add_(K1, K2, KD, KG, KK, KB)
# 4.12.2026: tabliczki oznaczające miejsca przyrodnicze (bez strzałki, skrypty/tabliczki_miejsc.py) – każda na nowym słupku, jednostronna jak drogowskaz
_TM = json.load(open(f"{O}/tabliczki_miejsc/manifest.json")) if __import__('os').path.exists(f"{O}/tabliczki_miejsc/manifest.json") else []
NTM = len(_TM); KTM = [(NTM * (280 + 30 + a), NTM * (280 + 30 + b)) for a, b in VAR]
ALL_TM = [(ALL[i][0] + KTM[i][0], ALL[i][1] + KTM[i][1]) for i in range(3)]
r1n = lambda ps: ", ".join(str(p["nr"]) for p in sorted(ps, key=lambda p: p["nr"]))
lo_hi = lambda v: f"{f1(v[0][0])}–{f1(v[2][1])} tys. zł"     # od wariantu A min do wariantu C max
T1 = TR[0]; km = lambda v: f"{v:.1f}".replace(".", ",")
e1n = {p["nr"] for p in e1}
forest_routes = [r for r in TR if any(isinstance(k, int) and k not in e1n for k in r["seq"])]
BOX = ParagraphStyle("box", **{**base, "fontSize": 10, "leading": 14.2, "textColor": INK}, leftIndent=12, bulletIndent=0, spaceAfter=4)
BOXH = ParagraphStyle("boxh", fontName="Inter-Bold", fontSize=10, leading=13, textColor=colors.HexColor("#8a5300"), spaceAfter=6)
box = [Paragraph("W SKRÓCIE", BOXH)] + [Paragraph(t, BOX, bulletText="•") for t in [
    f"<b>Rowerowa obwodnica DW 906 – {km(T1['km'])} km</b> z Sośnicy przez Piasek, Bukowiec i Strzebiń do Prądów, bocznymi ulicami i drogami leśnymi; przy okazji omija też DW 908 między Sośnicą a Piaskiem. "
    f"Samą drogą wojewódzką (poza chodnikiem i drogą rowerową) jedzie się tylko ok. {T1['dw'] * 1000:.0f} m. To odpowiedź na brak drogi rowerowej "
    "Bukowiec – Strzebiń – Prądy – Koszęcin.",
    f"<b>Etap 1 – Strzebiń i cała obwodnica DW 906: {lo_hi(E1)}</b>. {len(e1)} słupków (w tym {len(c_ex) + len(r1_ex)} już stojących słupków z nazwami ulic), {NE1} tabliczek.",
    f"<b>Etap 2 – trasy leśne z Nadleśnictwem Koszęcin: {lo_hi(E2)}</b>. Słupki w lasach Nadleśnictwa Koszęcin tworzą trasy do Kalet, Boronowa, Koszęcina i Drutarni.",
    "<b>Pilotaż dla całej gminy</b> – Strzebiń może przetrzeć szlak: metoda, wzór tabliczek i numeracja węzłów są gotowe do wprowadzenia w kolejnych sołectwach."]]
bt = Table([[box]], colWidths=[W]); bt.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), GREEN), ("LEFTPADDING", (0, 0), (-1, -1), 12),
    ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)])); jasna(bt)
st.append(bt); st.append(Spacer(1, 8))
st.append(Paragraph("Strzebiń jest ze wszystkich stron otoczony szlakami rowerowymi – od południa Leśno Rajza i Mała Panew, od zachodu Czarno-Biały Śląsk "
                    "(szlaki LGD z projektu TRASA), od północy Liswarciański Szlak Rowerowy – ale żaden z nich nie prowadzi przez samą wieś. "
                    "Strzebiń może być miejscem, które je łączy. Proponuję ten HUB oznakować prostymi tabliczkami "
                    "kierunkowymi dla rowerzystów: nazwa miejscowości lub miejsca, odległość i strzałka.", LEAD))
import glob as _gb
plates = ["S17_T1", "S17_T4", "S27_T4", "S09_T4", "S21_T4"]   # przykłady (strzałka i długość z bieżącej przebudowy)
pw = (W - 6 * mm) / 2
imgs = [Image(sorted(_gb.glob(f"{O}/tabliczki/png/{p}_*.png"))[0], width=pw, height=pw / 4) for p in plates]
grid = Table([[imgs[0], imgs[1]], [imgs[2], imgs[3]], [imgs[4], Paragraph("Przykładowe tabliczki 800 × 200 mm (wzór „HUB Strzebiń”): "
              "niebieskie – miejscowości, zielone – szlaki i przyroda, brązowe – historia i kultura, grafitowe – infrastruktura, pomarańczowe – sport, czerwone – gastronomia.", SMALL)]],
             colWidths=[pw + 3 * mm, pw + 3 * mm])
grid.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
st.append(grid)
st.append(Paragraph("Tabliczki nie są znakami drogowymi ani znakami szlaków turystycznych i ich nie zastępują. Sama nazwa „system informacji kierunkowej” "
                    "nie zwalnia z uzgodnień: lokalizację każdej tabliczki trzeba uzgodnić z zarządcą drogi, a w lesie z Nadleśnictwem Koszęcin.", SMALL))
# 12.11.2026: definicja projektu – lokalny system informacji kierunkowej (nie nowe szlaki, nie znaki drogowe)
st.append(Paragraph("Czym jest projekt", H2))
st.append(Paragraph("<b>HUB rowerowy Strzebiń to lokalny system informacji kierunkowej dla rowerzystów</b> – drogowskazy informacyjne w punktach "
                    "rozjazdów i skrzyżowań, które pokazują, jak dojechać do pobliskich miejscowości, obiektów i atrakcji i ile to kilometrów. "
                    "System <b>uzupełnia</b> istniejącą infrastrukturę turystyczną i rowerową – nie zastępuje oznakowania drogowego "
                    "ani oficjalnych szlaków turystycznych.", P))
for t_ in [f"<b>Węzły</b> – tabliczki stanęłyby tam, gdzie rowerzysta musi wybrać kierunek jazdy ({NPOST} proponowanych lokalizacji z numerami).",
           "<b>Kierunki i odległości</b> – informują, dokąd prowadzi droga, niezależnie od przebiegu konkretnych tras.",
           f"<b>{len(TR)} tras pokazowych</b> – to propozycje przejazdu istniejącymi drogami, a nie nowe oficjalne szlaki.",
           "<b>Własna identyfikacja wizualna</b> – spójny wygląd, kolory i oznaczenia, wyraźnie inne niż znaki drogowe i szlaki PTTK."]:
    st.append(Paragraph(t_, BUL, bulletText="•"))
st.append(Paragraph("Nie prosimy więc gminy o utworzenie nowych szlaków. Proponujemy uporządkowany, lokalny system drogowskazów, który pomaga "
                    "mieszkańcom i turystom poruszać się po istniejących drogach – do formalnego uzgodnienia z zarządcami dróg i Nadleśnictwem Koszęcin. "
                    "Czym system różni się od oznakowania szlaków R-4 i po co kółka tras – zob. uzasadnienie na końcu opisu.", P))

# 12.11.2026: warunek – współpraca Gminy Koszęcin i Nadleśnictwa Koszęcin (udział lasów w sieci tras i w słupkach)
import json as _js
from shapely.geometry import shape as _sh
from shapely.ops import unary_union as _uu, transform as _tr
from pyproj import Transformer as _T
_tf = _T.from_crs(4326, 2180, always_xy=True).transform
_las = _tr(_tf, _uu([_sh(f["geometry"]).buffer(0) for f in _js.load(open(f"{S}/dane/osm2_clean.geojson"))["features"]
                     if f["geometry"]["type"] in ("Polygon", "MultiPolygon") and (f["properties"].get("landuse") == "forest" or f["properties"].get("natural") == "wood")])).buffer(15)
_siec = _uu([_tr(_tf, _sh(f["geometry"])) for f in _js.load(open(f"{O}/drogowskazy_trasy.geojson"))["features"] if str(f["properties"].get("alt")) != "True"])
KM_SIEC, KM_LAS = _siec.length / 1000, _siec.intersection(_las).length / 1000
N_LAS = sum(1 for p in DP["posts"] if p["who"] == "nadl_K")
import collections as _co
_poza = _co.Counter(p.get("gmina", "Koszęcin") for p in DP["posts"] if p.get("gmina", "Koszęcin") != "Koszęcin")
_n = sum(_poza.values())
_ile = f"{_n} proponowany słupek leśny wypada" if _n == 1 else (f"{_n} proponowane słupki leśne wypadają" if 2 <= _n % 10 <= 4 and not 12 <= _n % 100 <= 14 else f"{_n} proponowanych słupków leśnych wypada")
_gd = [("Kalet" if g == "Kalety" else f"gminy {g}") + f" ({n})" for g, n in _poza.most_common()]
POZA = (f" Część proponowanych słupków leśnych wypada na terenie " + (", ".join(_gd[:-1]) + " i " + _gd[-1] if len(_gd) > 1 else _gd[0])
        + " – tam również decyduje Nadleśnictwo, a sąsiednie gminy warto poinformować.") if _poza else ""
# 19.11.2026: wariant A (wg Bartosza) – nie „warunek”, tylko zaproszenie do wspólnego uzgodnienia tras leśnych
wsp_box = Table([[[Paragraph("TRASY LEŚNE – RAZEM Z NADLEŚNICTWEM KOSZĘCIN", BOXH), Paragraph(
    f"Duża część okolicy Strzebinia to lasy – około {KM_LAS / KM_SIEC * 100:.0f}% sieci tras pokazowych ({km(KM_LAS)} z {km(KM_SIEC)} km) prowadzi drogami leśnymi, "
    f"a {N_LAS} z {NPOST} proponowanych słupków stanęłoby w lasach Nadleśnictwa Koszęcin. Ulice i drogi gminne należą do Gminy Koszęcin, drogi leśne – do Nadleśnictwa, "
    "dlatego słupki w lasach wymagają jego zgody i wskazania dróg, po których można jeździć rowerem. Etap 1 (Strzebiń i obwodnica DW 906) prawie w całości dotyczy "
    "dróg gminnych, a trasy leśne z etapu 2 można uzgodnić z Nadleśnictwem w dalszej kolejności. Obie instytucje mają siedziby w Koszęcinie, co ułatwia rozmowy."
    + POZA, ParagraphStyle("boxp", parent=BOX, leftIndent=0))]]], colWidths=[W])
wsp_box.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 12),
    ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)])); jasna(wsp_box)
st.append(Spacer(1, 6)); st.append(wsp_box)
print(f"opis: lasy {KM_LAS:.1f} z {KM_SIEC:.1f} km tras, słupki w lasach {N_LAS}/{NPOST}")

st.append(Paragraph("Po co to robimy", H2))
st += bullets([
    "<b>Bezpieczny objazd DW 906</b> – brak drogi rowerowej wzdłuż drogi wojewódzkiej wraca na każdym zebraniu od lat. W samym Strzebiniu jest już "
    "droga rowerowa wzdłuż DW 906 (od słupka 25 do 16, ok. 1,5 km) i bezpieczny chodnik (od słupka 27 do 25), ale brakuje połączeń z Bukowcem, Prądami i Koszęcinem. "
    "Oznakowanie tras obok DW 906, z utwardzeniem najgorszych odcinków, to szybka i wielokrotnie tańsza alternatywa niż budowa drogi rowerowej.",
    "<b>Turystyka</b> – oznakowany HUB przyciągnie turystów rowerowych, a ci, którzy już przejeżdżają szlakami, zatrzymają się przy ciekawych miejscach.",
    "<b>Uroki sołectwa i gminy</b> – tabliczki poprowadzą do zabytków, miejsc spotkań, przyrody i lokalnych punktów.",
    "<b>Połączenia, o których mało kto wie</b> – coraz więcej mieszkańców to osoby napływowe, które znają tylko główne drogi.",
    "<b>Stan dróg</b> – projekt porządkuje wiedzę o drogach łączących miejscowości i wskazuje odcinki wymagające naprawy."])

st.append(Paragraph("Proponowane trasy rowerowe", H2))
st.append(Paragraph(f"Proponuję {['','jedną','dwie','trzy','cztery','pięć','sześć','siedem','osiem','dziewięć','dziesięć','jedenaście','dwanaście'][len(TR)]} tras pokazowych poprowadzonych drogami, "
                    "przy których proponuję drogowskazy (mapa 1). Ciąg liczb to numery słupków – trasę można opisać jednym zdaniem na ulotce, "
                    "stronie gminy czy profilu sołectwa.", P))
def seqs(r): return " → ".join(str(k) if isinstance(k, int) else ("kościół św. Trójcy" if k == "Trójca" else ("Kalety (stadion Unii)" if k == "Kalety Unia" else k)) for k in r["seq"])
pc = lambda r: (round(r['pav'] / r['km'] * 100), round(r.get('grv', 0) / r['km'] * 100))
st.append(table([["Trasa", "Przebieg (numery słupków)", "km", "Asfalt / kostka", "Szuter", "Grunt.", "DW 906*"]] +
    [[f"<b>{r['id']}. {r['name']}</b>" + (f"<br/>{r['sub']}" if r['sub'] else ""), seqs(r), km(r['km']),
      f"{pc(r)[0]}%", f"{pc(r)[1]}%", f"{100 - sum(pc(r))}%", f"{r['dw'] * 1000:.0f} m" if r['dw'] else "–"] for r in TR],
    [40 * mm, W - 40 * mm - 77 * mm, 14 * mm, 16 * mm, 13 * mm, 13 * mm, 15 * mm]))
st.append(Paragraph("Nawierzchnia według OpenStreetMap: asfalt / kostka – asfalt, beton, kostka (oraz ulice bez opisu nawierzchni); "
                    "szuter – drogi z kruszywa i dobre drogi leśne; gruntowe – pozostałe drogi polne i leśne. Do potwierdzenia w terenie.", SMALL))
st.append(Paragraph("* „DW 906” – tylko jazda jezdnią wojewódzkiej (głównie krótki fragment Katowickiej w Bukowcu i przejazdy w poprzek); "
                    "nie obejmuje istniejącej drogi rowerowej (słupki 25–16) ani chodnika (27–25) wzdłuż DW 906. "
                    f"Trasa 1 jest w całości w etapie 1. Trasy {', '.join(r['id'] for r in forest_routes)} prowadzą także przez lasy – "
                    "do ich pełnego oznakowania potrzebne są słupki z etapu 2, z udziałem Nadleśnictwa Koszęcin.", SMALL))
st.append(Spacer(1, 3))
st.append(Paragraph("<b>Trasa 1 to rowerowa obwodnica DW 906.</b> Zamiast budowy drogi rowerowej wzdłuż drogi wojewódzkiej (Bukowiec – Strzebiń – Prądy, a na początku także DW 908 Sośnica – Piasek) "
                    "rowerzysta jedzie bocznymi ulicami – 1 Maja, Lompy, Wojska Polskiego, Kościuszki, Ligonia – i drogami leśnymi. "
                    f"Z DW 906 styka się tylko na ok. {T1['dw'] * 1000:.0f} m. Gmina może za ok. {lo_hi(E1)} (cały etap 1) dać mieszkańcom objazd "
                    "całego problematycznego odcinka: wystarczą tabliczki na istniejących i kilku nowych słupkach oraz utwardzenie najgorszych odcinków."
                    + (f" <b>Wariant 1a:</b> w środku Strzebinia trasa może też jechać istniejącą drogą rowerową wzdłuż DW 906 "
                       f"({' → '.join(map(str, TR1A['seq']))}, {km(TR1A['km'])} km) zamiast ulicą 1 Maja." if TR1A else ""), P))

st.append(Paragraph("Propozycja: numery węzłów i paski tras na słupkach", H2))
st.append(Table([[Image(f"{O}/paski_demo.png", width=40 * mm, height=40 * 110 / 120 * mm),
    Paragraph("Na wzór holenderskiej sieci węzłów rowerowych każdy słupek miałby swój numer – ten sam na mapach, w katalogu i na tablicach z mapą "
              "(„Jesteś przy węźle 25”). Numer byłby na opasce owiniętej wokół słupka, powtórzony trzy razy, więc widać go z każdej strony. "
              "To oznaczenie pomocnicze: drogowskazy prowadziłyby tak samo, a numery pozwalają opisać trasę jednym zdaniem. Kolor morski wybrano tak, "
              "by nie mylił się ze znakami szlaków ani z oznaczeniami sieci uzbrojenia (gaz – żółty, woda – niebieski, hydranty – czerwony). "
              "Pod numerem węzła byłyby 3-centymetrowe paski w kolorach tras, które przez ten słupek przebiegają, z numerem trasy – zawsze od góry "
              "według numeru (na przykładzie: słupki 25, 41 i 48). Kolory są te same co na mapie tras, więc rowerzysta jadący np. czerwoną trasą 1 "
              "na każdym słupku widziałby swój czerwony pasek z „1”. Przy zmianie przebiegu trasy wystarczy wymienić pasek.", SMALL)]],
    colWidths=[44 * mm, W - 44 * mm], style=[("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))

st.append(Spacer(1, 4))
st.append(Table([[Image(f"{O}/kropki_demo.png", width=62 * mm, height=62 * 200 / 800 * mm),
    Paragraph(f"<b>Numery tras na tabliczkach (generator V22).</b> Przy nazwie celu stałyby kółka z numerami tras w ich kolorach – np. „Łazy ①④⑥” "
              f"mówi od razu, że w tę stronę jedzie trasa 1, 4 i 6. Kółko dostaje cel, do którego trasa prowadzi co najmniej przez 1 km "
              f"(lub większość drogi); cele bliżej niż 1 km są bez kółek. Razem {NKROP} kółek na {NKT} tabliczkach, bez wydłużania żadnej tabliczki. "
              "Kółka są w plikach do druku, a przy zmianie przebiegu trasy wystarczy dokleić lub zakleić kółko-naklejkę Ø31 mm – tabliczka zostaje. "
              "Paski na słupkach zostają jako potwierdzenie trasy przy samym węźle.", SMALL)]],
    colWidths=[66 * mm, W - 66 * mm], style=[("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))

st.append(Paragraph("Co obejmuje projekt", H2))
st.append(table([
    ["Element", "Zakres"],
    ["Etap 1 – Strzebiń i obwodnica DW 906", f"{len(e1)} lokalizacji: {len(c_ex) + len(r1_ex)} istniejących słupków z nazwami ulic (podpinamy tabliczki), {len(c_new)} nowych w gminie i {len(r1_las)} w lasach między Sośnicą, Piaskiem i Bukowcem (słupki {r1n(r1_las)}, z Nadl. Koszęcin); {NE1} tabliczek"],
    ["Etap 2 – trasy leśne i uzupełnienia", f"{NOPT} lokalizacji: {NFOR} w lasach Nadleśnictwa Koszęcin oraz {len(o_gm)} dodatkowych na terenie gminy; {NPL - NE1} tabliczek"],
    ["Tabliczki", f"razem {NPL} tabliczek 800 × 200 mm, dibond z drukiem dwustronnym"],
    ["Odległości", "liczone po drogach, z preferencją dróg utwardzonych i odcinków sprawdzonych w terenie; kierunki przejrzane ręcznie słupek po słupku"],
    ["Połączenia ze szlakami", "Prądy → Leśno Rajza (ok. 2,3 km), Łazy → Liswarciański Szlak Rowerowy (ok. 1,8 km); tabliczki do szlaków LGD z projektu TRASA: Czarno-Biały Śląsk (słupki 23, 36, 37 – 0,8–1,5 km) i Mała Panew (słupek 4 w Kaletach – 1,8 km) oraz do Szlaku Liswarciańskiego (słupki 12 i 49 w Łazach)"],
    ["Stan dróg", "ok. 18 km zmierzonych w terenie; 8 odcinków (2,2 km) średniej lub złej jakości; mapa dróg do sprawdzenia"],
    ["Miejsca przyrodnicze", "drogowskazy do Torfowiska w Strzebiniu (słupki 3 i 24), Łąki Trzcionki (18, 34), łąki trzęślicowej w Kaletach (5), Źródła Liswarty (12, 49), "
     "rezerwatu Góra Grojec (48) i ścieżki edukacyjnej Nadleśnictwa „Szlakiem Kropli Wody” (36, 37); tam, gdzie miejsce nie ma jeszcze oznakowania – "
     f"tabliczki z jego nazwą bez strzałki ({NTM} szt., wykaz w wersji pełnej)"],
    ["Cele lokalne", "kościoły św. Krzyża i św. Trójcy, pomnik J. Ligonia, kapliczka w Łazach, Piekarniok, GOSiR, boisko w Strzebiniu, planowane stacje napraw rowerów (fundusz sołecki 2027; przy boisku także WC); gastronomia – przykładowo (Zagroda u Czesi, Baza, Bistro Moderno; na mapach także Beczka i Pod Pałacem w Koszęcinie, restauracje w Piasku i Sośnicy)"],
], [44 * mm, W - 44 * mm]))
st.append(Spacer(1, 4))
st += bullets([
    "<b>Punkty gastronomiczne są tylko przykładowe</b> – rowerzystów na pewno interesują, ale lista powinna być ustalona wspólnie i na równych zasadach.",
    "<b>Lokalizacje i kierunki są do dyskusji</b> – z Radą Sołecką, mieszkańcami i zarządcami dróg.",
    "<b>Fundusz sołecki 2027</b> już obejmuje dwa miejsca odpoczynku dla rowerzystów ze stacjami naprawy (przy pomniku J. Ligonia i przy boisku) "
    "oraz dwie tablice o historii (Piekarniok, pomnik J. Ligonia) – oznakowanie HUB-u będzie do nich prowadzić."])

st.append(CondPageBreak(95 * mm)); st.append(Paragraph("Kosztorys (szacunkowy, brutto)", H2))
st.append(Paragraph("Kwoty oparte na cenach z ofert internetowych z listopada 2026 r. – wymagają zapytania ofertowego. Warianty materiału A, B i C – opis w tabeli pod kosztorysem.", SMALL))
st.append(Spacer(1, 3))
st.append(table([
    ["Część", "Słupki", "Tab.", "Wariant A", "Wariant B", "Wariant C"],
    ["1. Tabliczki na istniejących słupkach", f"{len(c_ex) + len(r1_ex)} istniejących", str(K1[0]), *map(rng, K1[2])],
    ["2. Nowe słupki z tabliczkami", f"{len(c_new)} {nowe(len(c_new))}", str(K2[0]), *map(rng, K2[2])],
    [f"3. Obwodnica DW 906 – lasy Sośnica–Piasek–Bukowiec (słupki {r1n(r1_las)})", f"{len(r1_las)} {nowe(len(r1_las))}", str(KD[0]), *map(rng, KD[2])],
    ["Etap 1 – Strzebiń i obwodnica DW 906", str(len(e1)), str(NE1), *map(rng, E1)],
    ["4. Trasy leśne – Nadleśnictwo Koszęcin", f"{len(o_K)} {nowe(len(o_K))}", str(KK[0]), *map(rng, KK[2])],
    ["5. Uzupełnienia na terenie gminy", f"{len(o_gm)} {nowe(len(o_gm))}", str(KG[0]), *map(rng, KG[2])],
    ["Etap 2 – trasy leśne i uzupełnienia", str(NOPT), str(NPL - NE1), *map(rng, E2)],
    ["Razem etap 1 i 2", f"{NPOST} ({NNEW} {nowe(NNEW)})", str(NPL), *map(rng, ALL)],
] + ([[f"6. Tabliczki oznaczające miejsca przyrodnicze (bez strzałki)", f"{NTM} {nowe(NTM)}", str(NTM), *map(rng, KTM)],
      ["Razem z tabliczkami miejsc", f"{NPOST + NTM}", str(NPL + NTM), *map(rng, ALL_TM)]] if NTM else []),
 [52 * mm, 22 * mm, 10 * mm, (W - 84 * mm) / 3, (W - 84 * mm) / 3, (W - 84 * mm) / 3], bold_rows=(4, 7, 8) + ((10,) if NTM else ())))
st.append(Spacer(1, 3))
st.append(Paragraph("Założenia: tabliczka z drukiem dwustronnym 70–200 zł zależnie od wariantu; mocowanie (obejmy i śruby nierdzewne) ok. 30 zł na tabliczkę; "
                    f"nowy słupek fi 60 mm z kotwą i montażem ok. 280 zł. Naklejki węzłów ({NPOST} szt.), paski tras (ok. {NPASK} szt.) i zapasowe kółka tras do doklejania – razem ok. 0,5–1 tys. zł dodatkowo. "
                    "Poza kosztorysem: ewentualne podsypanie i utwardzenie najgorszych odcinków (orientacyjnie 80–120 tys. zł za 1 km przy szerokości 3 m; "
                    "same odcinki trudne – ok. 0,7 km).", SMALL))
# 19.11.2026: co obejmują warianty materiału (pytanie Bartosza) – ceny tabliczek z VAR, trwałość wg kart folii (do potwierdzenia w ofercie)
st.append(CondPageBreak(70 * mm))
st.append(Paragraph("Co obejmują warianty", ParagraphStyle("h3w", parent=H2, fontSize=11.5, leading=14, spaceBefore=8)))
_v = [f"{a_}–{b_} zł" for a_, b_ in VAR]
st.append(table([
    ["", "Wariant A – ekonomiczny", "Wariant B – jak na wzorze", "Wariant C – najtrwalszy"],
    ["Płyta", "dibond 3 mm (kompozyt aluminium–tworzywo)", "dibond 3 mm", "aluminium 2,5–3 mm"],
    ["Kształt", "prostokąt – strzałka i grot nadrukowane", "cięta po obrysie – tabliczka sama jest strzałką (jak we wzorze)", "cięta po obrysie"],
    ["Nadruk", "druk UV na płycie, obustronnie", "folia z nadrukiem + laminat ochronny UV, obustronnie", "folia odblaskowa z nadrukiem, obustronnie"],
    ["Po zmroku", "bez odblasku", "bez odblasku", "odbija światło lampki rowerowej"],
    ["Trwałość (orient.)", "ok. 3–5 lat", "ok. 7 lat", "ok. 10–12 lat"],
    ["Tabliczka (2 strony)", _v[0], _v[1], _v[2]],
    ["Dla kogo", "najtańszy start, np. etap pilotażowy", "dobry stosunek ceny do trwałości", "drogi używane także po zmroku, najdłuższa żywotność"],
], [28 * mm, (W - 28 * mm) / 3, (W - 28 * mm) / 3, (W - 28 * mm) / 3]))
st.append(Spacer(1, 3))
st.append(Paragraph("We wszystkich wariantach to samo mocowanie (obejmy i śruby nierdzewne), te same słupki i ta sama treść tabliczek. "
                    "Trwałość według kart produktów folii (najdłuższe okresy tylko na aluminium) – do potwierdzenia w zapytaniu ofertowym; "
                    "warianty można też łączyć, np. C przy drogach głównych, A lub B w lasach.", SMALL))

st.append(Paragraph("Skąd wziąć środki", H2))
st += bullets([
    "<b>Fundusz sołecki</b> – oznakowanie można ująć we wniosku na 2028 r. (fundusz na 2027 r. już rozdysponowano).",
    "<b>Konkurs marszałkowski „Inicjatywa Sołecka”</b> – kategoria turystyki i krajoznawstwa; wniosek składa gmina; nabór zwykle na początku roku – termin na 2027 r. do sprawdzenia w ogłoszeniu Urzędu Marszałkowskiego.",
    "<b>Budżet gminy</b> – zgodnie ze Strategią Rozwoju Gminy Koszęcin 2025–2035 (słabość: niewystarczająca sieć tras rowerowych; cel II.2: oznakowane szlaki).",
    "<b>Partnerzy lokalni</b> – lokale i sklepy przy trasach mogą współfinansować przedsięwzięcie (np. ok. 2 tys. zł) w zamian za tabliczkę kierunkową do swojego "
    "lokalu na dwóch najbliższych słupkach na czas życia tabliczek; tabliczki pozostają własnością gminy, zasady jednakowe dla wszystkich. "
    "Cztery lokale pokryłyby znaczną część kosztu etapu 1.",
    "<b>Czyn społeczny</b> – montaż tabliczek na istniejących słupkach i przeglądy tras."])

st.append(Paragraph("Strzebiń jako pilotaż dla całej gminy", H2))
st.append(Paragraph("Projekt powstał tak, by dało się go wprowadzić w każdym sołectwie: ten sam wzór i kolory tabliczek, odległości liczone po drogach "
                    "z mapy OpenStreetMap, numery słupków jako węzły i te same mapy. Jeśli oznakowanie sprawdzi się w Strzebiniu, gmina może je rozszerzać "
                    "sołectwo po sołectwie, a trasy sąsiednich sołectw połączą się w jedną gminną sieć – bez zamawiania za każdym razem projektu od zera. "
                    "Już teraz trasy pokazowe prowadzą do Koszęcina, Kalet, Boronowa, Babienicy, Psar, Drutarni i Sośnicy – a Sośnica, z hotelem i restauracją, to naturalne miejsce wypadowe dla rowerzystów.", P))

st.append(Paragraph("Zgodność z Programem Rozwoju Dróg Rowerowych powiatu lublinieckiego 2021–2030", H2))
st.append(Paragraph("Gmina Koszęcin jest stroną <b>Programu Rozwoju Dróg Rowerowych na terenie gmin powiatu lublinieckiego na lata 2021–2030</b>, "
                    "opracowanego wspólnie przez Powiat Lubliniecki i osiem gmin (liderem porozumienia jest Gmina Lubliniec). Program wprost wskazuje kierunki, "
                    "na których leży HUB Strzebiń:", P))
st += bullets([
    "<b>Zadanie Gminy Koszęcin: „Budowa drogi rowerowej na odcinku Wierzbie–Koszęcin oraz Koszęcin–Strzebiń–Bukowiec”</b> – termin 2022–2027, "
    "prognozowany koszt 14 mln zł. Oznakowanie HUB-u i rowerowa obwodnica DW 906 (trasa 1: Bukowiec–Strzebiń) to tani pierwszy krok na tym samym kierunku: "
    "pokazuje ruch rowerowy i bezpieczne objazdy już dziś, zanim powstanie droga rowerowa.",
    "<b>Korytarz regionalny Konopiska – Koszęcin – Kalety</b> (13,4 km, z tego tylko 2 km istniejących dróg) oraz <b>Lubliniec – Koszęcin – Woźniki – Koziegłowy</b> "
    "(53 km) – nasze trasy łączą Koszęcin z Kaletami i Bukowcem istniejącymi drogami gminnymi i leśnymi.",
    "<b>„Aktualizacja i ujednolicenie oznakowania przebiegu dróg rowerowych na terenie powiatu lublinieckiego”</b> (zadanie Gminy Lubliniec, 2022–2025) – "
    "projekt tabliczek HUB-u jest gotowy do uzgodnienia z jednolitym oznakowaniem powiatu.",
    "Diagnoza programu: w gminie Koszęcin „cały system dróg rowerowych jest dopiero w trakcie powstawania”. Program przewiduje kierunek "
    "„Budowa i modernizacja infrastruktury towarzyszącej adekwatnej dla ruchu rowerowego wraz z systemem oznakowania” oraz produkt wizerunkowy "
    "promujący ruch rowerowy w powiecie – HUB (oznakowanie, stacje napraw z funduszu sołeckiego 2027, mapa i nawigacja „Jedź”) wpisuje się w oba.",
    "Program przyjmuje pojęcie „drogi rowerowe” obejmujące także trasy na terenach leśnych – tak jak sieć HUB-u, prowadzona w dużej części drogami "
    "Nadleśnictwa Koszęcin."])
st.append(Paragraph("Źródło: Program Rozwoju Dróg Rowerowych na terenie gmin powiatu lublinieckiego na lata 2021–2030 (wersja z 26.08.2021, wozniki.pl).", SMALL))

st.append(Paragraph("Spójność z sąsiadami – Program Rozwoju Tras Rowerowych powiatu tarnogórskiego", H2))
st.append(Paragraph("Sąsiedni powiat tarnogórski realizuje <b>Program Rozwoju Tras Rowerowych na lata 2022–2030</b>, przyjęty na podstawie listu intencyjnego "
                    "Powiatu Tarnogórskiego i dziewięciu gmin – w tym <b>Kalet</b> (Kalety, Krupski Młyn, Miasteczko Śląskie, Ożarowice, Radzionków, Świerklaniec, "
                    "Tarnowskie Góry, Tworóg, Zbrosławice). Program zakłada spójną sieć tras według wojewódzkich standardów infrastruktury rowerowej "
                    "(uchwała Zarządu Województwa Śląskiego z 2019 r.), jednolite oznakowanie i ma być podstawą do pozyskiwania środków zewnętrznych, "
                    "w tym z funduszy UE 2021–2027; pierwszy raport z monitoringu przewidziano na 2026 r.", P))
st += bullets([
    "<b>Kalety to wspólny punkt</b> – trzy trasy pokazowe HUB-u (2, 3 i 8) kończą się w Kaletach, a 6 proponowanych słupków leśnych wypada na ich terenie; "
    "HUB Strzebiń może się bezpośrednio połączyć z siecią tras powiatu tarnogórskiego.",
    "<b>Korytarz do Tarnowskich Gór</b> – rowerzyści z okolicy już jeżdżą do Tarnowskich Gór (przez Kalety i Tworóg); wspólne węzły "
    "pozwolą prowadzić ich dalej po planowanej sieci powiatu.",
    "<b>Gmina Koszęcin nie zostaje z tyłu</b> – sąsiedzi planują razem w skali powiatu; HUB Strzebiń jest gotowym, tanim pilotażem po stronie "
    "powiatu lublinieckiego, który można zgłaszać do tych samych źródeł finansowania i uzgadniać z sąsiadami."])
st.append(Paragraph("Źródło: Program Rozwoju Tras Rowerowych na obszarze gmin powiatu tarnogórskiego na lata 2022–2030 (konsultacje 2022, miasteczko-slaskie.pl).", SMALL))

st.append(Paragraph("Zawartość dokumentu i dalsze kroki", H2))
st.append(table([
    ["Strona", "Co zawiera"],
    ["Mapa 1", "Proponowane trasy rowerowe z numerami słupków, w tym rowerowa obwodnica DW 906"],
    ["Mapa 2", "Wszystkie słupki na tle szlaków – niebieskie: istniejące, pomarańczowe: nowe, fioletowe: opcjonalne"],
    ["Mapa 3", "Powiększenie Strzebinia z okolicą, w tym zbliżenia Łaz i skrzyżowań przy torach"],
    ["Mapa 4", "Stan dróg: odcinki średniej lub złej jakości (pomiary 2026) i drogi do sprawdzenia"],
    ["Naklejki i paski", "Każdy słupek z naklejką węzła i paskami tras w kolejności montażu, z legendą kolorów (wersja pełna)"],
    ["Katalog", "Każdy słupek z lokalizacją, uzgodnieniem i wszystkimi tabliczkami (wersja pełna)"],
    ["Online", "rowerowy-strzebin.smart-ant.pl – mapy w pełnej rozdzielczości (A2), trasy GPX, mapa wspólna stanu dróg i nawigacja rowerowa „Jedź” (Android – Google Play, iPhone – w przeglądarce)"],
], [32 * mm, W - 32 * mm]))
st.append(Spacer(1, 5))
st += bullets([
    "omówienie lokalizacji i kierunków – Rada Sołecka, zebranie wiejskie;",
    "objazd dróg omijających DW 906 i uzupełnienie pomiarów;",
    "wspólne spotkanie Urzędu Gminy i Nadleśnictwa Koszęcin: zgody zarządców dróg (gminnych i leśnych), podział zadań i kosztów, forma współpracy z partnerami;",
    "zapytanie ofertowe na tabliczki i mocowania; wybór wariantu materiału."])
st.append(Spacer(1, 8))
st.append(Paragraph("Przygotował: Bartosz · Strzebiń, listopad 2026 · dane map © autorzy OpenStreetMap (ODbL), piktogramy Tabler Icons (MIT)", SMALL))
# 12.11.2026: uzasadnienie – własny system informacji kierunkowej zamiast znaków R-4 (teksty.py, to samo co na stronie)
from reportlab.platypus import PageBreak
import sys as _sy, os as _os; _sy.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import teksty as TX
st.append(PageBreak())
st.append(Paragraph(TX.R4_TYTUL, ParagraphStyle("h2big", parent=H2, fontSize=15, leading=19, spaceBefore=0)))
for t_ in TX.R4_WSTEP: st.append(Paragraph(t_, P))
st.append(Paragraph(TX.R4_PYTANIE, H2))
st.append(Paragraph(TX.R4_DLACZEGO, P))
for k_, (h_, t_) in enumerate(TX.R4_ZALOZENIA, 1): st.append(Paragraph(f"<b>{h_}.</b> {t_}", BUL, bulletText=f"{k_}."))
st.append(Paragraph("Charakter projektowanego oznakowania", H2))
for t_ in TX.R4_CHARAKTER: st.append(Paragraph(t_, P))
pod = Table([[[Paragraph("PODSUMOWANIE", BOXH), Paragraph(TX.R4_PODSUMOWANIE, ParagraphStyle("boxp2", parent=BOX, leftIndent=0))]]], colWidths=[W])
pod.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), GREEN), ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
    ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)])); jasna(pod)
st.append(Spacer(1, 6)); st.append(pod)
st.append(CondPageBreak(70 * mm))
st.append(Paragraph(TX.KOLKA_TYTUL, ParagraphStyle("h2big2", parent=H2, fontSize=15, leading=19, spaceBefore=14)))
for t_ in TX.KOLKA_WSTEP: st.append(Paragraph(t_, P))
for k_, (h_, t_) in enumerate(TX.KOLKA_ZASADY, 1): st.append(Paragraph(f"<b>{h_}.</b> {t_}", BUL, bulletText=f"{k_}."))
pod2 = Table([[[Paragraph("W SKRÓCIE", BOXH), Paragraph(TX.KOLKA_PODSUMOWANIE, ParagraphStyle("boxp3", parent=BOX, leftIndent=0))]]], colWidths=[W])
pod2.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), GREEN), ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
    ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)])); jasna(pod2)
st.append(Spacer(1, 6)); st.append(pod2)
# 16.11.2026: podobne rozwiązania w Polsce (te same co na stronie i w piśmie) – argument, że lokalne oznakowanie to sprawdzona praktyka
st.append(CondPageBreak(60 * mm))
st.append(Paragraph("Podobne rozwiązania w innych gminach", ParagraphStyle("h2big3", parent=H2, fontSize=15, leading=19, spaceBefore=14)))
st.append(Paragraph(TX.PODOBNE_WSTEP, P))
for n_, t_, zr_ in TX.PODOBNE_PELNE:
    st.append(Paragraph(f"<b>{n_}.</b> {t_} Źródło: " + ", ".join(f"<link href='{u_}' color='#00737e'>{z_}</link>" for z_, u_ in zr_) + ".", P))
for t_ in TX.PODOBNE_STRZEBIN: st.append(Paragraph(t_, P))
st.append(Paragraph("Wzór drogowskazu i sposób montażu na istniejącym słupku z nazwą ulicy – zob. załącznik na kolejnej stronie.", P))
doc.build(st)
# załącznik A4: wzór drogowskazu i montaż (rysowany tym samym kodem co strona; potrzebne dane generatora z poprzedniej budowy strony)
_wz = f"{O}/_tmp/wzor.pdf"
if _os.path.exists(f"{O}/strona/lib/tabliczka-dane.js") and _os.system(f'python3 wzor_montazu.py "{O}/strona" "{_wz}" > /dev/null') == 0 and _os.path.exists(_wz):
    _w2 = PdfWriter(); [_w2.add_page(pg) for f_ in (f"{O}/_tmp/opis.pdf", _wz) for pg in PdfReader(f_).pages]; _w2.write(f"{O}/_tmp/opis.pdf")

# złożenie całości – 19.11.2026: wszystkie strony A4 pionowo (mapy A2 i wykaz pasków obrócone o 90° i zmniejszone),
# dwie wersje: skrócona (opis + mapy) i pełna (z naklejkami/paskami i katalogiem tabliczek)
from pypdf import Transformation, PageObject
A4W, A4H = 595.276, 841.89
def pion(pg):
    W_, H_ = float(pg.mediabox.width), float(pg.mediabox.height)
    if W_ <= H_ + 1: return pg
    k = min(A4H / W_, A4W / H_)
    nowa = PageObject.create_blank_page(width=A4W, height=A4H)
    dx, dy = (A4W - H_ * k) / 2, (A4H - W_ * k) / 2
    nowa.merge_transformed_page(pg, Transformation().scale(k, k).rotate(90).translate(H_ * k + dx, dy))
    return nowa
def zloz(czesci, plik):
    w = PdfWriter()
    for path, title, nr in czesci:
        pages = PdfReader(path).pages; pages = [pages[nr]] if nr is not None else list(pages)
        start = len(w.pages)
        for pg in pages: w.add_page(pion(pg))
        w.add_outline_item(title, start)
    w.add_metadata({"/Title": "Sołectwo Strzebiń jako HUB rowerowy – projekt oznakowania", "/Author": "Bartosz"})
    w.write(plik); return w
MAPY = [(f"{O}/_tmp/opis.pdf", "Opis projektu i kosztorys", None),
        (f"{O}/drogowskazy_trasy.pdf", "Mapa 1 – proponowane trasy rowerowe", None),
        (f"{O}/drogowskazy_mapy_komplet.pdf", "Mapa 2 – wszystkie słupki", 0),
        (f"{O}/drogowskazy_mapy_komplet.pdf", "Mapa 3 – Strzebiń (powiększenie)", 1),
        (f"{O}/drogowskazy_stan_drog.pdf", "Mapa 4 – stan dróg", None)]
zloz(MAPY, f"{O}/Solectwo_Strzebin_jako_HUB_rowerowy_skrot.pdf")
w = zloz(MAPY + [(f"{O}/paski_na_slupkach_wykaz.pdf", "Naklejki węzłów i paski tras na słupkach", None),
                 (f"{O}/drogowskazy_katalog.pdf", "Katalog słupków i tabliczek", None)]
             + ([(f"{O}/tabliczki_miejsc.pdf", "Tabliczki oznaczające miejsca", None)] if __import__('os').path.exists(f"{O}/tabliczki_miejsc.pdf") else []), f"{O}/Solectwo_Strzebin_jako_HUB_rowerowy.pdf")
import shutil; shutil.copy(f"{O}/_tmp/opis.pdf", f"{O}/Solectwo_Strzebin_jako_HUB_rowerowy_opis_i_kosztorys.pdf")
print("ok", len(w.pages))
