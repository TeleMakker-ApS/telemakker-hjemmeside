#!/usr/bin/env python3
"""
Bygger en underside pr. fag og "Fag"-menuen i toppen.

    python3 vaerktoej/byg-fagsider.py

HVAD DEN GOER
  1. Skriver tilbudsstyring-til-<fag>/index.html for hvert fag i FAG.
  2. Saetter "Fag"-menuen ind i forsidens top (mellem FAGMENU-markoererne),
     saa menuen altid matcher listen her.
  Sitemappet tager de nye sider med af sig selv (byg-sitemap.py).

HVORFOR ET SCRIPT: otte sider i haanden ville skride fra hinanden. Ret
teksten eller tilfoej et fag her, koer scriptet, og alle sider foelger med.

REGLER (se BRAND.md)
  - Kun fakta, der ogsaa staar paa forsiden. Lov ikke noget nyt.
  - Ingen grossistnavne i menuen, foer der faktisk er en kobling til dem.
  - Ingen opdigtede priser. Kun toemrer-eksemplet har tal, og det er det
    samme eksempel som paa forsiden.
"""
import html
import pathlib
import re

ROD = pathlib.Path(__file__).resolve().parent.parent
DOMAENE = "https://www.telemakker.dk"

# slug, navn (ental), navn (flertal), undertekst i menuen, overskrift,
# indledning, linjer i tilbuddet, typiske opkald [(titel, tekst)]
FAG = [
    dict(slug="tomrere", jeg='Jeg står på stilladset, når kunden ringer', sit='Du står på stilladset. Kunden ringer om en terrasse.', kender=['Du lover kunden et tilbud “i aften”, og så går der en uge.', 'Målene fra samtalen står på bagsiden af en kvittering fra trælasten.', 'Kunden har fået to andre tilbud, før du har sat dig ved computeren.'], ental="tømrer", flertal="tømrere", menu="Terrasse, gulv, vinduer",
         h1="Snak terrassen igennem. Tilbuddet ligger klar.",
         intro="Kunden ringer om en terrasse, et gulv eller nye vinduer. Du snakker med ham som altid. Når du lægger på, ligger tilbuddet klar med arbejdet, materialerne og dine egne priser.",
         linjer=["Nedrivning af det gamle dæk og bortkørsel", "Fundament, stolpesko og strøer",
                 "Lægning af terrassebrædder, skruet i skjult", "Trappe på tre trin og afsluttende kantliste"],
         opkald=[("Terrasse og trapper", "Mål, træsort, fundament og hvem der kører det gamle væk."),
                 ("Gulve", "Kvadratmeter, undergulv, lister og om møblerne skal flyttes."),
                 ("Vinduer og døre", "Antal, mål, lysninger og afdækning indvendigt."),
                 ("Tag og udhæng", "Sternbrædder, udhæng og hvad der skal stilladseres."),
                 ("Køkken og indretning", "Montering, tilpasning og hvad kunden selv har købt."),
                 ("Carport og skur", "Størrelse, tag, fundament og byggetilladelse.")]),
    dict(slug="vvs", jeg='Jeg ligger under en håndvask, når kunden ringer', sit='Du ligger under en håndvask. Kunden ringer om et nyt badeværelse.', kender=['Du tager telefonen med våde hænder og husker halvdelen bagefter.', 'Tilbuddet på badeværelset bliver skrevet ved køkkenbordet kl. 22.', 'Kunden ringer igen og spørger, om du har glemt hende.'], ental="VVS'er", flertal="VVS'ere", menu="Bad, varme, afløb",
         h1="Snak badeværelset igennem. Tilbuddet ligger klar.",
         intro="Kunden ringer om et nyt badeværelse, en utæt radiator eller et stoppet afløb. Du snakker med ham som altid. Når du lægger på, ligger tilbuddet klar med arbejdet, materialerne og dine egne priser.",
         linjer=["Nedtagning af gammelt toilet og håndvask", "Bruseniche, toilet og håndvask",
                 "Rørføring og tilslutning af vand og afløb", "Materialer fra din egen prisliste"],
         opkald=[("Badeværelse", "Bruseniche, toilet, håndvask, gulvvarme og hvem der laver fliserne."),
                 ("Varme", "Radiatorer, gulvvarme, fjernvarmeunit og hvor rørene skal føres."),
                 ("Afløb", "Stoppet afløb, ny gulvafløb og hvad der skal brydes op."),
                 ("Køkken", "Vandinstallation, opvaskemaskine og hvad kunden selv har købt."),
                 ("Varmepumpe", "Placering, eksisterende anlæg og hvad der skal fjernes."),
                 ("Vandvarmer og toilet", "Udskiftning, mærke og om det gamle skal køres væk.")]),
    dict(slug="elektrikere", jeg='Jeg står i en eltavle, når kunden ringer', sit='Du står i en eltavle. Kunden ringer om en ladestander.', kender=['Du noterer antal udtag på en papkasse og finder den ikke igen.', 'Fem små tilbud om ugen tager længere tid end de store.', 'Kunden har bestilt hos en anden, før dit tilbud er sendt.'], ental="elektriker", flertal="elektrikere", menu="Tavle, udtag, ladestander",
         h1="Snak tavlen igennem. Tilbuddet ligger klar.",
         intro="Kunden ringer om en ny eltavle, flere stikkontakter eller en ladestander. Du snakker med ham som altid. Når du lægger på, ligger tilbuddet klar med arbejdet, materialerne og dine egne priser.",
         linjer=["Udskiftning af eltavle med nye HPFI-relæer", "Nye stikkontakter og udtag",
                 "Opsætning af belysning", "Materialer fra din egen prisliste"],
         opkald=[("Eltavle", "Gammel tavle, antal grupper, HPFI og hvad der skal opdateres."),
                 ("Stikkontakter og udtag", "Antal, placering og om der skal fræses i væggen."),
                 ("Belysning", "Spots, udendørslys, lampeudtag og hvem der leverer lamperne."),
                 ("Ladestander", "Afstand fra tavlen, kabelføring og hvilken lader kunden har valgt."),
                 ("Køkken", "Ovn, kogeplade, emhætte og hvad køkkenfirmaet selv laver."),
                 ("Fejlfinding", "Hvad der slår fra, hvornår, og hvad kunden selv har prøvet.")]),
    dict(slug="malere", jeg='Jeg har penslen i hånden, når kunden ringer', sit='Du har penslen i hånden. Kunden ringer om en lejlighed.', kender=['Du stiller penslen fra dig, tager opkaldet og har maling på telefonen.', 'Kvadratmeterne bliver regnet ud om aftenen med en lommeregner.', 'Kunden spørger efter tilbuddet, før du har nået at skrive det.'], ental="maler", flertal="malere", menu="Indvendigt, facade, træværk",
         h1="Snak rummene igennem. Tilbuddet ligger klar.",
         intro="Kunden ringer om en lejlighed, der skal males, en facade eller vinduer, der trænger. Du snakker med ham som altid. Når du lægger på, ligger tilbuddet klar med arbejdet, materialerne og dine egne priser.",
         linjer=["Afdækning og forberedelse", "Spartling og slibning af vægge og loft",
                 "Maling af vægge og loft i to lag", "Materialer fra din egen prisliste"],
         opkald=[("Indvendig maling", "Antal rum, kvadratmeter, loft med eller uden, og om der bor nogen."),
                 ("Facade", "Højde, underlag, stillads og hvad der skal skrabes af først."),
                 ("Vinduer og træværk", "Antal rammer, kitning og om de skal males indvendigt også."),
                 ("Spartling", "Hvor slemme væggene er, og om det er fuldspartling eller pletspartling."),
                 ("Tapet", "Fjernelse af gammelt tapet, ny væv og hvem der vælger farven."),
                 ("Gulvbehandling", "Slibning, lak eller olie og om møblerne skal flyttes.")]),
    dict(slug="murere", jeg='Jeg har mørtel på hænderne, når kunden ringer', sit='Du har mørtel på hænderne. Kunden ringer om facaden.', kender=['Du kan ikke skrive noget ned, så du prøver at huske det hele.', 'Tilbuddet på facaden venter til weekenden.', 'Kunden har glemt, hvad I aftalte, når tilbuddet endelig kommer.'], ental="murer", flertal="murere", menu="Facade, fliser, skorsten",
         h1="Snak facaden igennem. Tilbuddet ligger klar.",
         intro="Kunden ringer om en facade, der skal fuges, et badeværelse eller en skorsten. Du snakker med ham som altid. Når du lægger på, ligger tilbuddet klar med arbejdet, materialerne og dine egne priser.",
         linjer=["Stillads og afdækning", "Udkradsning og omfugning af facade",
                 "Reparation af revner og skader", "Materialer fra din egen prisliste"],
         opkald=[("Facade og fuger", "Kvadratmeter, fugetype, stillads og hvor slem facaden er."),
                 ("Badeværelse og fliser", "Membran, fliser på gulv og væg og hvem der laver VVS."),
                 ("Skorsten", "Højde, inddækning, nedrivning eller reparation."),
                 ("Tilbygning", "Fundament, mure, og hvad tømreren og elektrikeren laver."),
                 ("Sokkel og puds", "Længde, skader og om der skal vandskures eller pudses."),
                 ("Klinker", "Rum, type, gulvvarme og hvad der skal brydes op først.")]),
    dict(slug="anlaegsgartnere", jeg='Jeg sidder i minigraveren, når kunden ringer', sit='Du sidder i minigraveren. Kunden ringer om en ny indkørsel.', kender=['Du slukker maskinen, tager opkaldet og starter igen uden noter.', 'Kvadratmeter og sten bliver regnet ud på en blyant i bilen.', 'Foråret er travlt, og tilbuddene hober sig op.'], ental="anlægsgartner", flertal="anlægsgartnere", menu="Belægning, terrasse, dræn",
         h1="Snak haven igennem. Tilbuddet ligger klar.",
         intro="Kunden ringer om en ny indkørsel, en terrasse eller vand, der står i græsset. Du snakker med ham som altid. Når du lægger på, ligger tilbuddet klar med arbejdet, materialerne og dine egne priser.",
         linjer=["Opgravning og bortkørsel af jord", "Afretning og stabilgrus",
                 "Lægning af belægningssten med kantsten", "Materialer fra din egen prisliste"],
         opkald=[("Belægning og indkørsel", "Kvadratmeter, sten, kantsten og hvad der skal graves af."),
                 ("Terrasse", "Fliser eller træ, niveau og trin ned til græsset."),
                 ("Hæk og beplantning", "Længde, planter og om den gamle hæk skal fjernes."),
                 ("Dræn", "Hvor vandet står, længde og hvor det skal ledes hen."),
                 ("Støttemur", "Højde, materiale og hvad der skal holdes tilbage."),
                 ("Græsplæne", "Kvadratmeter, rullegræs eller såning og jordforbedring.")]),
    dict(slug="kloakmestre", jeg='Jeg står i en udgravning, når kunden ringer', sit='Du står i en udgravning. Kunden ringer om et påbud fra kommunen.', kender=['Kunden forklarer længe om rotter og brønde, og du har ingen hånd fri.', 'Tilbuddet på separatkloakeringen tager en hel aften.', 'Kunden ringer til tre kloakmestre og tager den, der svarer først.'], ental="kloakmester", flertal="kloakmestre", menu="Separering, dræn, rotter",
         h1="Snak kloakken igennem. Tilbuddet ligger klar.",
         intro="Kunden ringer om separatkloakering, rotter i kloakken eller et dræn, der ikke virker. Du snakker med ham som altid. Når du lægger på, ligger tilbuddet klar med arbejdet, materialerne og dine egne priser.",
         linjer=["TV-inspektion af eksisterende ledninger", "Opgravning og udskiftning af ledning",
                 "Retablering af belægning", "Materialer fra din egen prisliste"],
         opkald=[("Separatkloakering", "Påbud fra kommunen, længde og hvor regnvandet skal hen."),
                 ("Rotter", "Hvor de er set, rottespærre og om der er brud på ledningen."),
                 ("Dræn", "Fugt i kælderen, omfangsdræn og dybde."),
                 ("Nedsivning", "Faskine, jordbund og afstand til huset."),
                 ("TV-inspektion", "Hvad kunden har oplevet, og hvor brønden ligger."),
                 ("Stoppet afløb", "Hvor det står til, hvor tit det sker, og hvad der er prøvet.")]),
    dict(slug="koeleteknikere", jeg='Jeg er ude på service, når kunden ringer', sit='Du er ude på service. Kunden ringer om et kølerum.', kender=['Du tager opkaldet mellem to anlæg og har ingen blok ved hånden.', 'Tilbud på varmepumper bliver skrevet om aftenen efter vagten.', 'Kunden har fået et tilbud fra en anden, før du er hjemme.'], ental="køletekniker", flertal="køleteknikere", menu="Kølerum, varmepumpe, service",
         h1="Snak anlægget igennem. Tilbuddet ligger klar.",
         intro="Kunden ringer om et kølerum, en varmepumpe eller et anlæg, der ikke køler. Du snakker med ham som altid. Når du lægger på, ligger tilbuddet klar med arbejdet, materialerne og dine egne priser.",
         linjer=["Demontering af eksisterende anlæg", "Levering og montering af nyt anlæg",
                 "Kølerør, påfyldning og indregulering", "Materialer fra din egen prisliste"],
         opkald=[("Kølerum", "Størrelse, temperatur, isolering og placering af aggregatet."),
                 ("Luft-til-luft varmepumpe", "Rum, placering af ude- og indedel og rørlængde."),
                 ("Køle- og frysemøbler", "Antal, type og om de gamle skal fjernes."),
                 ("Service", "Anlægstype, alder, fejlkode og hvornår det sidst blev efterset."),
                 ("Aircondition", "Rum, størrelse, solindfald og hvor udedelen må stå."),
                 ("Lækage", "Hvad der sker, kølemiddel og om anlægget er F-gas-pligtigt.")]),
]


def e(s):
    return html.escape(s, quote=True)


def fagmenu(aktiv=None, rod=""):
    punkter = "\n".join(
        f'        <a href="{rod}/tilbudsstyring-til-{f["slug"]}/"'
        + (' aria-current="page"' if f["slug"] == aktiv else "")
        + f'><b>{e(f["ental"].capitalize() if f["ental"][0].islower() else f["ental"])}</b><span>{e(f["jeg"])}</span></a>'
        for f in FAG)
    return f'''<details class="fagmenu">
      <summary>Vælg dit fag</summary>
      <div class="fagmenu-liste">
{punkter}
      </div>
    </details>'''


FAGMENU_CSS = """
/* FAG-MENU i toppen: en dropdown med en underside pr. fag. Bygges af
   vaerktoej/byg-fagsider.py. Synlig ogsaa paa mobil. */
.fagmenu{position:relative}
.fagmenu summary{list-style:none;cursor:pointer;color:rgba(255,255,255,.85);font-size:15.5px;padding:6px 0;user-select:none}
.fagmenu summary::-webkit-details-marker{display:none}
.fagmenu summary::after{content:"";display:inline-block;margin-left:7px;width:7px;height:7px;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:translateY(-3px) rotate(45deg)}
.fagmenu[open] summary::after{transform:translateY(1px) rotate(225deg)}
.fagmenu summary:hover{color:#fff}
.fagmenu-liste{position:absolute;top:calc(100% + 14px);left:50%;transform:translateX(-50%);width:330px;max-height:min(70vh,560px);overflow:auto;background:#fffdf9;border-radius:3px;box-shadow:0 18px 40px rgba(0,0,0,.35);padding:8px;z-index:30}
.fagmenu-liste a{display:block;padding:11px 14px;border-radius:3px;text-decoration:none;color:#1c1e1c}
.fagmenu-liste a b{display:block;font-weight:600;font-size:16px}
.fagmenu-liste a span{display:block;color:#6b665e;font-size:14px;margin-top:2px}
.fagmenu-liste a:hover,.fagmenu-liste a[aria-current]{background:#f2eee7}
@media(max-width:900px){header nav .fagmenu-liste a{display:block}.fagmenu-liste{left:auto;right:-90px;transform:none;width:min(330px,calc(100vw - 32px))}}
"""

MOBILMENU_CSS = """/* Menuknappen. Skjult paa computer, der staar menuen fremme. Paa mobil aabner
   den samme <nav> som computeren viser. Styres af /mobilmenu.js. */
.menuknap{display:none;order:9;flex:none;align-items:center;justify-content:center;width:48px;height:48px;padding:0;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18);border-radius:3px;color:#f1ece4;cursor:pointer}
.logind-mobil{display:none;flex:none;align-items:center;min-height:44px;padding:0 14px;font-size:15px;font-weight:600;text-decoration:none;color:#f1ece4;border:1px solid rgba(255,255,255,.18);border-radius:3px}
.menuknap:focus-visible{outline:2px solid #e3c99f;outline-offset:2px}
.menuknap svg{display:block;fill:none;stroke:currentColor;stroke-width:2}
.menuknap__luk,.menuknap[aria-expanded="true"] .menuknap__aaben{display:none}
.menuknap[aria-expanded="true"] .menuknap__luk{display:inline}
@media(max-width:900px){
  .menuknap{display:flex}
  .logind-mobil{display:flex;margin-left:auto}
  header nav a.nav-logind{display:none}
  header nav{display:none}
  header.menu-aaben nav{display:flex;position:absolute;top:100%;left:0;right:0;flex-direction:column;align-items:stretch;gap:0;padding:4px 24px 18px;background:var(--antracit);border-bottom:1px solid rgba(255,255,255,.12);max-height:calc(100vh - 70px);max-height:calc(100dvh - 70px);overflow-y:auto}
  header.menu-aaben nav>a:not(.knap){padding:13px 0;font-size:17px;color:#f1ece4;border-top:1px solid rgba(255,255,255,.12)}
  header.menu-aaben nav>a:not(.knap):first-child{border-top:0}
  header.menu-aaben nav a.knap{margin-top:14px;padding:13px 18px;text-align:center}
}
@media(max-width:900px){
  section[id]{scroll-margin-top:70px}
  .fagmenu summary{padding:13px 0;font-size:17px;color:#f1ece4}
  .fagmenu-liste{position:static;width:auto;max-height:none;margin:0 0 14px;box-shadow:none;transform:none}
}
"""

FAGMENU_JS = """<script>
/* Fag-menuen lukker, naar man klikker ved siden af eller trykker Esc. */
(function(){var m=document.querySelector('.fagmenu');if(!m)return;
document.addEventListener('click',function(e){if(m.open&&!m.contains(e.target))m.open=false});
document.addEventListener('keydown',function(e){if(e.key==='Escape')m.open=false});})();
</script>"""

SIDE = """<!doctype html>
<html lang="da">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tilbudsstyring til {flertal} | TeleMakker</title>
<meta name="description" content="{beskrivelse}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:locale" content="da_DK">
<meta property="og:url" content="{url}">
<meta property="og:title" content="Tilbudsstyring til {flertal} | TeleMakker">
<meta property="og:description" content="Du snakker med kunden. Tilbuddet ligger klar, når du lægger på.">
<meta property="og:image" content="https://www.telemakker.dk/billeder/deling.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/skrift/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" as="image" href="/billeder/foto-rundsav-1200.webp" media="(max-width:800px)" fetchpriority="high">
<link rel="preload" as="image" href="/billeder/foto-rundsav-2400.webp" media="(min-width:801px)" fetchpriority="high">
<!-- Bygget af vaerktoej/byg-fagsider.py. Ret i scriptet, ikke her. -->
<style>
@font-face{{font-family:Archivo;src:url(/skrift/archivo.woff2) format('woff2');font-weight:100 900;font-display:swap}}
:root{{--antracit:#1b1e21;--antracit-lys:#24282c;--antracit-moerk:#141618;--birk:#e3c99f;--lys:#f1ece4;--daempet:#b9b2a8;--papir:#fffdf9;--blaek:#1c1e1c;--kant:rgba(227,201,159,.18)}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--antracit);color:var(--lys);font:400 17px/1.65 Archivo,-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased}}
a{{color:inherit}}
h1,h2,h3{{font-weight:700;letter-spacing:-.02em;line-height:1.12;margin:0}}
h2{{font-size:clamp(26px,3.2vw,38px);margin-bottom:14px}}
h3{{font-size:18.5px;margin-bottom:6px}}
p{{margin:0 0 14px}}
.baand{{max-width:1120px;margin:0 auto;padding:0 24px}}
.knap{{display:inline-block;padding:13px 22px;border-radius:3px;font-weight:600;text-decoration:none;border:1.5px solid transparent;font-size:16px}}
.knap.lys{{background:#fff;color:var(--blaek)}}
.knap.birk{{background:var(--birk);color:var(--blaek)}}
.knap.hul{{border-color:rgba(255,255,255,.45);color:#fff}}
.knap.moerk{{background:var(--antracit);color:#fff}}
header{{background:var(--antracit);border-bottom:1px solid rgba(255,255,255,.08);position:sticky;top:0;z-index:20}}
header .baand{{display:flex;justify-content:space-between;align-items:center;height:70px;gap:16px}}
.logo{{font-weight:700;font-size:21px;letter-spacing:-.02em;text-decoration:none;color:#fff}}
.logo b{{color:var(--birk);font-weight:700}}
header nav{{display:flex;gap:24px;align-items:center}}
header nav a{{text-decoration:none;font-size:15.5px;color:rgba(255,255,255,.85)}}
header nav a.knap{{color:var(--blaek);padding:10px 18px}}
{fagmenu_css}
{mobilmenu_css}
.hero{{background:var(--antracit) center/cover no-repeat;background-image:linear-gradient(to bottom,rgba(27,30,33,0) calc(100% - 120px),#1b1e21 100%),url(/billeder/foto-rundsav-1200.webp);padding:clamp(56px,9vw,120px) 0 clamp(56px,8vw,100px)}}
@media(min-width:801px){{.hero{{background-image:linear-gradient(to bottom,rgba(27,30,33,0) calc(100% - 120px),#1b1e21 100%),url(/billeder/foto-rundsav-2400.webp)}}}}
.hero .emne{{display:block;color:var(--birk);font-size:clamp(17px,1.6vw,21px);font-weight:700;margin-bottom:12px;letter-spacing:-.01em}}
.hero h1{{font-size:clamp(32px,4.4vw,56px);max-width:20ch;margin-bottom:22px;color:#fff}}
.hero .under{{font-size:clamp(17px,1.5vw,20px);color:rgba(255,255,255,.86);max-width:42ch;margin-bottom:30px}}
.hero .knapper{{display:flex;gap:12px;flex-wrap:wrap}}
.brod{{color:var(--daempet);max-width:62ch;font-size:17.5px}}
section{{padding:clamp(56px,8vw,96px) 0}}
.lys-sek{{background:var(--antracit-lys)}}
.kender{{padding-top:clamp(40px,6vw,72px)}}
.kender-liste{{list-style:none;padding:0;margin:26px 0 22px;display:grid;gap:10px;max-width:780px}}
.kender-liste li{{background:var(--antracit-lys);border-left:3px solid var(--birk);border-radius:3px;padding:16px 20px;font-size:18px;color:var(--lys)}}
.trin{{list-style:none;padding:0;margin:34px 0 0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;counter-reset:t}}
.trin li{{background:var(--antracit);border:1px solid var(--kant);border-radius:3px;padding:20px 18px;counter-increment:t}}
.trin li::before{{content:counter(t);display:block;color:var(--birk);font-weight:700;font-size:28px;margin-bottom:8px}}
.trin p{{color:var(--daempet);font-size:15.5px;margin:0}}
@media(max-width:900px){{.trin{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media(max-width:520px){{.trin{{grid-template-columns:1fr}}}}
.eksempel{{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:clamp(28px,5vw,64px);align-items:start;margin-top:34px}}
.eksempel figure{{margin:0;background:var(--papir);border-radius:3px;overflow:hidden;box-shadow:0 18px 40px rgba(0,0,0,.35)}}
.eksempel img{{display:block;width:100%;height:auto}}
.linjer{{background:var(--papir);color:var(--blaek);border-radius:3px;padding:20px 22px}}
.linjer h3{{color:var(--blaek);font-size:16px;text-transform:uppercase;letter-spacing:.08em;margin-bottom:10px}}
.linjer table{{width:100%;border-collapse:collapse;font-size:15.5px}}
.linjer td{{padding:9px 0;border-bottom:1px solid #e6e1d8;vertical-align:top}}
.linjer td:last-child{{text-align:right;white-space:nowrap;padding-left:14px}}
.linjer tr.ialt td{{border-bottom:0;font-weight:700;font-size:17px;padding-top:14px}}
.linjeliste{{list-style:none;margin:0;padding:0;font-size:15.5px}}
.linjeliste li{{padding:9px 0;border-bottom:1px solid #e6e1d8}}
.linjer .note{{font-size:13.5px;color:#5d5a54;margin:12px 0 0}}
@media(max-width:860px){{.eksempel{{grid-template-columns:1fr}}}}
.opgaver{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:30px}}
.opgave{{background:var(--antracit-lys);border:1px solid var(--kant);border-radius:3px;padding:18px 20px}}
.opgave p{{color:var(--daempet);font-size:15.5px;margin:0}}
@media(max-width:860px){{.opgaver{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media(max-width:520px){{.opgaver{{grid-template-columns:1fr}}}}
.faq{{margin-top:26px;max-width:780px}}
.faq details{{border-bottom:1px solid var(--kant);padding:4px 0}}
.faq summary{{cursor:pointer;list-style:none;font-weight:600;font-size:18px;padding:16px 30px 16px 0;position:relative}}
.faq summary::-webkit-details-marker{{display:none}}
.faq summary::after{{content:"+";position:absolute;right:4px;top:12px;color:var(--birk);font-size:24px;font-weight:400}}
.faq details[open] summary::after{{content:"–"}}
.faq details p{{color:var(--daempet);margin:0 0 18px}}
.cta .boks{{background:var(--antracit-lys);color:var(--lys);border:1px solid var(--kant);border-left:3px solid var(--birk);border-radius:3px;padding:clamp(26px,4vw,44px);display:flex;justify-content:space-between;align-items:center;gap:24px 40px;flex-wrap:wrap}}
.cta h2{{color:#fff;margin-bottom:10px}}
.cta p{{color:#cfc8bd;margin:0;max-width:56ch}}
.cta .knap{{white-space:nowrap}}
.cta .andre{{max-width:none;margin:34px 0 0;padding-top:22px;border-top:1px solid var(--kant);font-size:15px;color:var(--daempet);display:flex;flex-wrap:wrap;gap:10px 22px;line-height:1.5}}
.andre b{{color:var(--birk);font-weight:600;white-space:nowrap}}
.andre a{{color:var(--lys);text-decoration:none;border-bottom:1px solid rgba(227,201,159,.35);white-space:nowrap}}
.andre a:hover{{color:#fff;border-bottom-color:var(--birk)}}
footer{{background:var(--antracit-moerk);padding:44px 0 30px;font-size:15px}}
footer .baand{{display:flex;gap:60px;flex-wrap:wrap}}
footer .fod-gruppe{{display:flex;flex-direction:column;gap:4px}}
footer .fod-gruppe b{{color:var(--birk);font-weight:600}}
footer .fod-gruppe a{{text-decoration:none;color:var(--lys)}}
footer .fod-adresse{{display:block;border-top:1px solid rgba(255,255,255,.1);margin-top:30px;padding-top:20px;color:var(--daempet)}}
{beregner_css}
</style>
<script type="application/ld+json">
{{"@context":"https://schema.org","@graph":[
{{"@type":"WebPage","@id":"{url}#side","url":"{url}","name":"Tilbudsstyring til {flertal}","inLanguage":"da-DK","isPartOf":{{"@id":"https://www.telemakker.dk/#website"}},"publisher":{{"@id":"https://www.telemakker.dk/#organisation"}},"breadcrumb":{{"@id":"{url}#sti"}}}},
{{"@type":"BreadcrumbList","@id":"{url}#sti","itemListElement":[{{"@type":"ListItem","position":1,"name":"TeleMakker","item":"https://www.telemakker.dk/"}},{{"@type":"ListItem","position":2,"name":"Tilbudsstyring til {flertal}","item":"{url}"}}]}}]}}
</script>
<script src="/maaling.js" defer></script>
</head>
<body>

<header>
  <div class="baand">
    <a class="logo" href="/">Tele<b>Makker</b></a>
    <a class="logind-mobil" href="https://app.telemakker.dk">Log ind</a>
    <button class="menuknap" type="button" aria-label="Åbn menu" aria-expanded="false" aria-controls="hovedmenu">
      <svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path class="menuknap__aaben" d="M3 6h18M3 12h18M3 18h18"/><path class="menuknap__luk" d="M5 5l14 14M19 5L5 19"/></svg>
    </button>
    <nav id="hovedmenu">
      {fagmenu}
      <a href="#saadan">Sådan virker det</a>
      <a href="/priser/">Priser</a>
      <a href="#spoergsmaal">Spørgsmål</a>
      <a class="nav-logind" href="https://app.telemakker.dk">Log ind</a>
      <a href="/proev/" class="knap birk">Prøv gratis</a>
    </nav>
  </div>
</header>
<script src="/mobilmenu.js" defer></script>

<main id="indhold">

<section class="hero">
  <div class="baand">
    <h1><span class="emne">Tilbudsstyring til {flertal}</span>{sit}</h1>
    <p class="under">Du snakker med kunden, som du plejer. Når du lægger på, ligger tilbuddet klar med arbejdet, materialerne og dine egne priser. Så er aftenen din igen.</p>
    <div class="knapper">
      <a class="knap birk" href="/proev/">Prøv gratis</a>
      <a class="knap hul" href="#tilbud">Se et tilbud</a>
    </div>
  </div>
</section>

<section class="kender">
  <div class="baand">
    <h2>Kender du det?</h2>
    <ul class="kender-liste">
{kender}
    </ul>
    <p class="brod">Det er ikke håndværket, der tager tiden. Det er papirarbejdet bagefter.</p>
  </div>
</section>

{beregner}

<section id="saadan" class="lys-sek">
  <div class="baand">
    <h2>Fra opkald til færdigt tilbud</h2>
    <p class="brod">Du skal ikke lære et nyt program. Du skal bare tage telefonen.</p>
    <ol class="trin">
      <li><h3>Kunden ringer</h3><p>På dit eget nummer. Det, der står på bilen og visitkortet, bliver.</p></li>
      <li><h3>Kunden siger ja</h3><p>Kunden bliver spurgt, om samtalen må optages. Siger han nej, gemmes der intet.</p></li>
      <li><h3>Tilbuddet ligger klar</h3><p>Arbejdet, materialerne, tidsplanen og forbeholdene. Med dine priser og dit logo.</p></li>
      <li><h3>Du retter og sender</h3><p>Læs det igennem, ret det, du vil, og send. Intet går til kunden, før du trykker.</p></li>
    </ol>
  </div>
</section>

<section id="tilbud">
  <div class="baand">
{eksempel}
  </div>
</section>

<section class="lys-sek">
  <div class="baand">
    <h2>Det ringer dine kunder om</h2>
    <p class="brod">Det, du alligevel spørger om i telefonen, ender i tilbuddet.</p>
    <div class="opgaver">
{opkald}
    </div>
  </div>
</section>

<section id="spoergsmaal">
  <div class="baand">
    <h2>Det vil du sikkert spørge om</h2>
    <div class="faq">
      <details><summary>Skal jeg skifte telefonnummer?</summary><p>Nej. Du beholder dit eget nummer. Kunderne ringer, som de plejer, og du tager telefonen, som du plejer.</p></details>
      <details><summary>Hvad hvis kunden ikke vil optages?</summary><p>Så bliver der ikke optaget noget, og der gemmes ingen tekst. Opkaldet går stadig igennem, og du skriver tilbuddet selv, som du plejer.</p></details>
      <details><summary>Taler der en robot med mine kunder?</summary><p>Nej. Kun beskeden om samtykke er automatisk. Resten af samtalen er dig.</p></details>
      <details><summary>Hvor kommer priserne fra?</summary><p>Fra din egen prisliste og din egen timepris. Ikke fra et gennemsnit. Er en pris ikke nævnt, står feltet tomt, så du selv udfylder det.</p></details>
      <details><summary>Sender den tilbuddet af sig selv?</summary><p>Aldrig. Du læser det igennem og trykker selv på knappen. Har du koblet din egen Outlook eller Gmail på, kommer det fra din egen adresse.</p></details>
      <details><summary>Passer det til alle opgaver?</summary><p>Nej. Nogle opgaver er for særlige til et udkast. Så skriver du det selv. Det er stadig dit tilbud.</p></details>
      <details><summary>Hvor ligger mine data?</summary><p>Inden for EU. Det står i databehandleraftalen under <a href="/juridisk/">Juridisk</a>.</p></details>
    </div>
  </div>
</section>

<section class="cta">
  <div class="baand">
    <div class="boks">
      <div>
        <h2>Er du {ental}? Prøv det gratis</h2>
        <p>Se et færdigt tilbud på din egen opgave. Det koster ikke noget, og du skal ikke bruge betalingskort.</p>
      </div>
      <a class="knap birk" href="/proev/">Prøv gratis</a>
    </div>
    <p class="andre"><b>Andre fag:</b>{andre_fag}<a href="/">Alle håndværkere</a></p>
  </div>
</section>

</main>

<footer>
  <div class="baand">
    <div class="fod-gruppe">
      <b>Juridisk</b>
      <a href="/juridisk/handelsbetingelser/">Handelsbetingelser</a>
      <a href="/juridisk/databehandleraftale/">Databehandleraftale</a>
      <a href="/juridisk/privatlivspolitik/">Privatlivspolitik</a>
    </div>
    <div class="fod-gruppe">
      <b>Kontakt</b>
      <a href="tel:+4570180303">70 18 03 03</a>
      <a href="mailto:kontakt@telemakker.dk">kontakt@telemakker.dk</a>
      <a href="https://app.telemakker.dk">Log ind</a>
    </div>
    <div class="fod-gruppe">
      <b>Følg os</b>
      <a href="https://www.facebook.com/people/TeleMakker/61595907249174/" rel="noopener" target="_blank">Facebook</a>
      <a href="https://www.instagram.com/telemakker/" rel="noopener" target="_blank">Instagram</a>
    </div>
  </div>
  <div class="baand fod-adresse">TeleMakker ApS &middot; CVR 46720253 &middot; Platanvej 5, 1. 67., 1810 Frederiksberg C</div>
</footer>
{fagmenu_js}
{beregner_js}
</body>
</html>
"""

TOMRER_EKSEMPEL = """    <h2>Et rigtigt tømrertilbud: nyt terrassedæk</h2>
    <p class="brod">Bygget ud fra én samtale om et terrassedæk i lærk på ca. 24 m². Kunden ser dit firmanavn, dit CVR og dine priser. Nederst står én linje om, at tilbuddet er lavet med TeleMakker.</p>
    <div class="eksempel">
      <figure><img src="/billeder/tilbud-1.png" width="1190" height="1683" loading="lazy" decoding="async" alt="Første side af et tømrertilbud på nyt terrassedæk i lærk, med arbejde og materialer på hver sin linje."></figure>
      <div>
        <div class="linjer">
          <h3>Arbejdet</h3>
          <table>
            <tr><td>Nedrivning af det gamle dæk og bortkørsel</td><td>3.124,80 kr.</td></tr>
            <tr><td>Fundament, stolpesko og strøer</td><td>5.728,80 kr.</td></tr>
            <tr><td>Lægning af terrassebrædder, skruet i skjult</td><td>9.374,40 kr.</td></tr>
            <tr><td>Trappe på tre trin og afsluttende kantliste</td><td>3.645,60 kr.</td></tr>
            <tr class="ialt"><td>Samlet pris inkl. moms</td><td>40.158,88 kr.</td></tr>
          </table>
          <p class="note">Materialer, tidsplan og forbehold står på resten af tilbuddet. Alle oplysninger i eksemplet er opdigtede.</p>
        </div>
        <p class="brod" style="margin-top:22px">Materialerne slås op i din egen prisliste fra grossisten, og din timepris ganges på timerne. Blev en pris ikke nævnt i samtalen, står feltet tomt. Det bliver aldrig udfyldt med et gæt.</p>
      </div>
    </div>"""


def eksempel(f):
    if f["slug"] == "tomrere":
        return TOMRER_EKSEMPEL
    rows = "\n".join(f"            <li>{e(l)}</li>" for l in f["linjer"])
    return f"""    <h2>Sådan ser tilbuddet ud</h2>
    <p class="brod">Linjerne bliver skrevet ud fra det, du og kunden siger i telefonen. Kunden ser dit firmanavn, dit CVR og dine priser. Nederst står én linje om, at tilbuddet er lavet med TeleMakker.</p>
    <div class="eksempel">
      <figure><img src="/billeder/tilbud-1.png" width="1190" height="1683" loading="lazy" decoding="async" alt="Eksempel på et færdigt tilbud med firmanavn, CVR, arbejde og materialer på hver sin linje."></figure>
      <div>
        <div class="linjer">
          <h3>Typiske linjer</h3>
          <ul class="linjeliste">
{rows}
          </ul>
          <p class="note">Eksemplet til venstre er et tømrertilbud. Dit eget tilbud får linjer fra din samtale og priser fra din prisliste.</p>
        </div>
        <p class="brod" style="margin-top:22px">Materialerne slås op i din egen prisliste fra grossisten, og din timepris ganges på timerne. Blev en pris ikke nævnt i samtalen, står feltet tomt. Det bliver aldrig udfyldt med et gæt.</p>
      </div>
    </div>"""


# ------------------------------------------------------------------
# BEREGNEREN. Markup og script hentes direkte fra forsiden, saa tal og
# standardvaerdier altid er de samme begge steder. Ret dem paa forsiden
# (index.html) og koer dette script igen.
# ------------------------------------------------------------------
# BEREGNERENS CSS TRAEKKES UD AF FORSIDEN, ikke skrevet af. Den gamle
# udgave var en haandkopi af .regne-reglerne, og da forsiden fik en ny
# beregner 6. oktober 2026, stod kopien og pegede paa klasser, der ikke
# fandtes mere. Nu foelger reglerne med, naar forsiden aendrer sig.
#
# .baand HEDDER NOGET ANDET HER. Paa forsiden er .baand en vandret
# stribe og .ramme beholderen; paa fagsiderne er .baand selve beholderen.
# Sektionen faar derfor sin egen klasse, regne-afsnit, og de faa
# forside-klasser, den bruger indeni (.ramme, .mini, .intro), faar en
# afgraenset kopi, saa de ikke blander sig med fagsidens egne.
def beregner_css(forside_css):
    regler = []
    for m in re.finditer(r"(^|\n)((?:\.regn|\.skyder|\.svar)[^{\n]*\{[^}]*\})", forside_css):
        regler.append(m.group(2))
    if not regler:
        raise SystemExit("Fandt ingen .regn/.skyder/.svar-regler i forsidens CSS")
    shim = """/* BEREGNEREN: reglerne herunder er trukket ud af forsidens <style> */
:root{--streg-moerk:#33383d}
.regne-afsnit{background:var(--papir);color:var(--blaek);padding:clamp(64px,8vw,120px) 0}
.regne-afsnit h2{color:var(--blaek)}
.regne-afsnit .skyder label,.regne-afsnit .skyder output{color:var(--blaek)}
.regne-afsnit .ramme{max-width:1240px;margin:0 auto;padding:0 20px}
.regne-afsnit .mini{font-size:12px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:#9a7f4d;margin:0 0 14px}
.regne-afsnit h2{font-size:clamp(30px,4vw,46px);line-height:1.08;letter-spacing:-.03em}
.regne-afsnit .intro{margin-top:18px;max-width:58ch;color:var(--daempet);font-size:19px}
@media(max-width:900px){.regne-afsnit .regn{grid-template-columns:minmax(0,1fr);gap:38px}}
"""
    return shim + "\n".join(regler)



def hent_beregner():
    """Henter beregnerens markup, script og CSS fra forsiden.

    REPARERET 11. OKTOBER 2026. Fra 6. til 11. oktober kunne vaerktoejet
    ikke koere: forsiden havde faaet en ny beregner (<section
    class="baand baand--papir" id="regn">), og udtraekket ledte efter
    den gamle. Fagsiderne stod stille i fem dage og baerer en aeldre
    beregner med et andet timetal, se STATUS.md.

    Tre ting hentes nu, saa de ikke kan drive hver for sig:
      markup   sektionen id="regn", med den ydre klasse skrevet om til
               regne-afsnit (se beregner_css for hvorfor)
      script   linjen med `roligt` og selve Beregneren-blokken
      css      .regn/.skyder/.svar-reglerne fra forsidens <style>
    """
    s = (ROD / "index.html").read_text(encoding="utf-8")
    m = re.search(r'<section class="baand baand--papir" id="regn">.*?</section>', s, re.S)
    if not m:
        raise SystemExit("Fandt ikke beregneren paa forsiden (section id=\"regn\")")
    markup = m.group(0).replace('<section class="baand baand--papir" id="regn">',
                                '<section class="regne-afsnit" id="regn">', 1)

    rolig = re.search(r"var roligt = [^;]+;", s)
    blok = re.search(r"// -+ Beregneren -+\n.*?\n\}\)\(\);", s, re.S)
    if not rolig or not blok:
        raise SystemExit("Fandt ikke beregnerens script paa forsiden")
    script = "<script>\n" + rolig.group(0) + "\n" + blok.group(0) + "\n</script>"

    stil = s[s.index("<style>") + 7 : s.index("</style>")]
    return markup, script, beregner_css(stil)



def beregner(f, markup):
    return markup.replace("Hvor mange timer bruger du som håndværker på tilbud?",
                          f"Hvor mange timer bruger du som {e(f['ental'])} på tilbud?")


def andre_fag(f):
    return "".join(f'<a href="/tilbudsstyring-til-{a['slug']}/">{e(a['flertal'].capitalize() if a['flertal'][0].islower() else a['flertal'])}</a>'
                   for a in FAG if a["slug"] != f["slug"])

def byg_side(f):
    url = f"{DOMAENE}/tilbudsstyring-til-{f['slug']}/"
    opkald = "\n".join(f'      <div class="opgave"><h3>{e(t)}</h3><p>{e(p)}</p></div>' for t, p in f["opkald"])
    besk = (f"Tilbudsstyring til {f['flertal']}: Du snakker med kunden i telefonen, og tilbuddet "
            f"ligger klar med dine egne priser, når du lægger på. Du retter og sender.")
    s = SIDE.format(flertal=e(f["flertal"]), ental=e(f["ental"]), url=url, beskrivelse=e(besk),
                    sit=e(f["sit"]), kender="\n".join(f"      <li>{e(k)}</li>" for k in f["kender"]), eksempel=eksempel(f), opkald=opkald,
                    fagmenu=fagmenu(f["slug"]), fagmenu_css=FAGMENU_CSS, mobilmenu_css=MOBILMENU_CSS, fagmenu_js=FAGMENU_JS,
                    beregner=beregner(f, BEREGNER[0]), andre_fag=andre_fag(f), beregner_css=BEREGNER[2], beregner_js=BEREGNER[1])
    mappe = ROD / f"tilbudsstyring-til-{f['slug']}"
    mappe.mkdir(exist_ok=True)
    (mappe / "index.html").write_text(s, encoding="utf-8")
    print(f"{mappe.name}/index.html")


def opdater_forside():
    """Saetter Fag-menuen, dens CSS og script ind paa forsiden mellem markoerer."""
    p = ROD / "index.html"
    s = p.read_text(encoding="utf-8")
    blok_nav = "<!-- FAGMENU START -->\n      " + fagmenu() + "\n      <!-- FAGMENU SLUT -->"
    blok_css = "/* FAGMENU-CSS START */" + FAGMENU_CSS + "/* FAGMENU-CSS SLUT */"
    blok_js = "<!-- FAGMENU-JS START -->\n" + FAGMENU_JS + "\n<!-- FAGMENU-JS SLUT -->"
    if "<!-- FAGMENU START -->" in s:
        s = re.sub(r"<!-- FAGMENU START -->.*?<!-- FAGMENU SLUT -->", lambda m: blok_nav, s, flags=re.S)
        s = re.sub(r"/\* FAGMENU-CSS START \*/.*?/\* FAGMENU-CSS SLUT \*/", lambda m: blok_css, s, flags=re.S)
        s = re.sub(r"<!-- FAGMENU-JS START -->.*?<!-- FAGMENU-JS SLUT -->", lambda m: blok_js, s, flags=re.S)
    else:
        # FORSIDEN HAR SIN EGEN "DIT FAG"-SEKTION siden 6. oktober 2026 og
        # ingen markoerer. Saa roerer vi den ikke. Foer stod her en
        # assert paa en menu, der ikke findes mere, og den vaeltede hele
        # koerslen efter at fagsiderne var skrevet.
        print("index.html: ingen FAGMENU-markoerer, forsiden er ikke roert")
        return
    p.write_text(s, encoding="utf-8")
    print("index.html: Fag-menu opdateret")


if __name__ == "__main__":
    BEREGNER = hent_beregner()
    for f in FAG:
        byg_side(f)
    opdater_forside()
