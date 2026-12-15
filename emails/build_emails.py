"""Build the January 2027 invitation emails: one Kajabi HTML fragment per email
variant (inline styles, table layout) plus a preview page with a copy button.

Copy source: eva-i-provence/plans/261202-1830-live-qa-romjul/invitation-emails-copy.md
Run: python3 emails/build_emails.py
"""
import html
import re
from pathlib import Path

OUT = Path(__file__).parent
IMG = "https://haphuongharley-wq.github.io/eva-januar-2027-preview/emails/img/"
URL = "https://challenge.evaiprovence.no/januar"

# Campaign palette (same as the registration page)
C = {
    "outer": "#EEF4F8", "card": "#FFFFFF", "sky": "#DCE9F1", "sky_soft": "#F3F7FA",
    "slate": "#4F6B7D", "ink": "#22323D", "body": "#36434C", "muted": "#56646E",
    "tomato": "#C8473B", "hair": "#E2E8EC",
    "serif": "Georgia,'Times New Roman',serif", "sans": "Helvetica,Arial,sans-serif",
}

PS_NOT_REC = "Spørretimen tas ikke opp. Vil du se hvordan jeg gjør det, må du være med live."

# Blocks: ("p", text) · ("h", heading) · ("list", [items]) · ("parts", [(title, text), ...])
# · ("button", label) · ("sign", closing). Text supports **bold** and ⟦placeholder⟧.
PARTS_E1 = [
    ("1. En kort video – lørdag 2. til onsdag 6. januar",
     "På under 20 minutter får du hele grunnmuren: hvorfor dietter sjelden varer, de fire smaksgrepene vi bruker "
     "i nesten hvert måltid her i Provence, og hvordan tallerkenen ser ut i praksis. Har du sett foredraget mitt før, "
     "får du det viktigste samlet – akkurat når du trenger det."),
    ("2. Q&A + matprepp, live på Zoom – tirsdag 5. januar kl. 19",
     "Her svarer jeg på spørsmålene dine, og jeg viser deg hvordan jeg forbereder ukas middager – på én time. "
     "Søndag ettermiddag: radioen på, og ovnen dufter av hvitløk og rosmarin. En time senere har jeg gjort tirsdagen min en stor tjeneste. "
     "Og helt til slutt deler jeg en oppskrift – bare med dere som er med live."),
]

E2_BODY = [
    ("p", "Hei {{ first_name }},"),
    ("p", "Har du allerede bestemt hva du skal kutte i januar?"),
    ("p", "Etter jula kjennes kroppen som en julestrømpe stappet full. Og det er nå tanken pleier å komme: «Fra 1. januar skal alt bort.»"),
    ("p", "Mange har lyst på en detox nå. Jeg forstår det godt. Men en detox er over før den har begynt å smake."),
    ("p", "Så i dag vil jeg gi deg noe du kan beholde – fordi det er godt."),
    ("h", "Rosa vinteriste med hibiskus og blodappelsin"),
    ("list", ["Hibiskuste, trukket og avkjølt – gir dyp rosa farge og en frisk, syrlig smak",
              "Saften av 1 blodappelsin (ca. 1 dl), og noen skiver i mugga",
              "1 kanelstang og litt mynte"]),
    ("p", "Hell alt i en glassmugge og sett den i kjøleskapet. Et høyt glass med is, syrlig hibiskus og en skvis blodappelsin er det første som får deg til å kjenne deg lettere igjen."),
    ("p", "Du åpner kjøleskapet, og der står den rosa mugga og gløder. Du drikker fordi du har lyst – ikke fordi du burde."),
    ("h", "Og et lite triks: isbiter med Provence-vri"),
    ("p", "Frys sitronskall og rosmarin, eller granateplekjerner og mynte, i isbitbrettet. Ha i to isbiter i et glass vann, hør det klirre – og plutselig føles en vanlig tirsdag som en terrasse i Provence."),
    ("p", "Jeg finner ikke opp hjulet her. Men det er utrolig hvor mye mer du får lyst til å drikke et glass vann når det smaker og ser så nydelig ut."),
    ("p", "Ser du hva du gjorde nå? Du kuttet ingenting. Du la til noe som smaker godt. **Det er sånn jeg tror 2027 blir bedre.**"),
    ("p", "I januar viser jeg deg hvordan du gjør det samme – på tallerkenen:"),
    ("parts", [("Lørdag 2. januar kl. 08.00", "En kort, gratis video. Den ligger ute til onsdag 6. januar."),
               ("Tirsdag 5. januar kl. 19 · Q&A + matprepp, live på Zoom",
                "Jeg svarer på spørsmålene dine og viser deg hvordan jeg forbereder ukas middager – på én time. Én time på søndag – og resten av uka står middagen nesten klar når du kommer hjem. Og helt til slutt deler jeg en oppskrift – bare med dere som er med live.")]),
]

E3_BODY = [
    ("p", "Hei {{ first_name }},"),
    ("p", "⟦Eva: en kort åpningsscene – lyset over åsene, en kopp pumpkin spice-kaffe, årets siste dager⟧"),
    ("p", "Akkurat nå sitter mange og skriver lister over alt de skal kutte i januar. Jeg har lyst til å gi deg en annen liste."),
    ("h", "Først: tre høydepunkter fra 2026"),
    ("p", "Skriv ned tre høydepunkter fra året som har gått. Ikke tenk dem – skriv dem. Når de står på papiret, blir de plutselig ekte."),
    ("h", "Så: Legg til-lista"),
    ("p", "Lag en liste over det du vil ha MER av i 2027. Ikke det du skal slutte med. Det du vil legge til. Tre til fem ting holder."),
    ("p", "Mer smak. Mer farge på tallerkenen. Mer tid ute i dagslys. Mer ro. Mer meg."),
    ("p", "Det er ikke en restart fra scratch. Det er en restart der du tar med deg alt det gode – og legger til litt mer."),
    ("h", "Min liste"),
    ("p", "Jeg lager aldri nyttårsforsetter. I stedet velger jeg ett ord eller uttrykk for året. I 2023 var det «HER & NÅ». I 2025 var det «MEG SELV FØRST». Og i 2026: «Aldri mer ‹skal bare først›»."),
    ("p", "⟦Eva: legg til-lista di for 2027, og ordet ditt for 2027⟧"),
    ("p", "**Svar meg gjerne med én ting du vil legge til. Jeg leser alt.**"),
    ("p", "På lørdag kommer videoen. Der viser jeg deg hvordan du legger til – på tallerkenen. Og på tirsdag viser jeg deg matpreppen som gjør at middagen nesten lager seg selv:"),
    ("parts", [("Lørdag 2. januar kl. 08.00", "Den gratis videoen. Den ligger ute til onsdag 6. januar."),
               ("Tirsdag 5. januar kl. 19 · Q&A + matprepp, live på Zoom",
                "Jeg svarer på spørsmålene dine og viser deg hvordan jeg forbereder ukas middager – på én time. Én time på søndag – og resten av uka står middagen nesten klar når du kommer hjem. Og helt til slutt deler jeg en oppskrift – bare med dere som er med live.")]),
]

EMAILS = [
    {
        "id": "E1", "send": "Fredag 18.12 kl. 08.00", "to": "Hele lista, unntatt kunder",
        "subject": "Hva kutter du først i januar?", "subject_b": "Et bedre 2027, uten å kutte alt",
        "preview": "En gratis video og en kveld live med meg, 5. januar",
        "hero": ("e1-hero.jpg", "Eva med en kasse ferske grønnsaker hjemme i Provence"),
        "body": [
            ("p", "Hei {{ first_name }},"),
            ("p", "For et par uker siden spurte jeg i nyhetsbrevet: **Hva kutter du først i januar?**"),
            ("p", "Takk til alle som svarte! De fleste skrev det samme: det søte. Kakene, sjokoladen, alt som blir liggende igjen etter jul."),
            ("p", "Men mange skrev også noe annet. At det ikke hjelper å gå for hardt ut. At januar blir lang og grå når alt skal bort. At de egentlig bare har lyst på noe lett – og noe godt."),
            ("p", "Det har jeg tenkt mye på. For jeg tror ikke 2027 blir et bedre år av at du kutter mest. **Jeg tror det blir bedre av at du legger til.**"),
            ("p", "Derfor har jeg laget to ting til deg i januar. Begge er gratis."),
            ("parts", PARTS_E1),
            ("button", "Ja, jeg blir med →"),
            ("p", "Når du melder deg på, kan du skrive spørsmålet ditt i skjemaet. Det er de spørsmålene jeg svarer på, så skriv gjerne det du faktisk lurer på."),
            ("sign", "Ha en fin førjulshelg,"),
            ("ps", PS_NOT_REC + " Vil du ha svar på spørsmålet ditt, må du være med live tirsdag 5. januar kl. 19."),
        ],
    },
    {
        "id": "E2", "send": "Søndag 27.12 kl. 10.00", "to": "Hele lista, unntatt kunder (påmeldte og ikke påmeldte)",
        "subject": "Har du allerede bestemt hva du skal kutte?", "subject_b": "En detox er over før den har begynt å smake",
        "preview": "En rosa mugge i kjøleskapet – og januar starter med noe som smaker godt",
        "hero": ("e2-hero.jpg", "Appelsin, kanel og rosmarin på et vinterbord (byttes med Evas bilde av den rosa mugga)"),
        "body": E2_BODY + [
            ("button", "Ja, jeg blir med →"),
            ("sign", "God romjul,"),
            ("ps", PS_NOT_REC + " Er du allerede påmeldt, trenger du ikke gjøre noe mer. Har du ikke sendt meg spørsmålet ditt ennå, kan du bare svare på denne e-posten."),
        ],
    },
    {
        "id": "E3", "send": "Onsdag 30.12 kl. 10.00", "to": "Hele lista, unntatt kunder (påmeldte og ikke påmeldte)",
        "subject": "Hva legger du til i 2027?", "subject_b": "Jeg kutter ingenting i 2027",
        "preview": "Alle skriver lister over hva de skal kutte. Her er en annen liste.",
        "hero": ("e3-hero.jpg", "Eva i vintersol i Provence"),
        "body": E3_BODY + [
            ("button", "Meld meg på før videoen kommer →"),
            ("sign", "Godt nyttår!"),
            ("ps", PS_NOT_REC + " Er du allerede påmeldt, kommer lenken til videoen rett i innboksen din lørdag morgen. Vil du at jeg skal svare på spørsmålet ditt tirsdag, kan du skrive det i svaret ditt."),
        ],
    },
]

P = f"margin:0 0 18px;font-family:{C['sans']};font-size:17px;line-height:1.65;color:{C['body']}"


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", rf'<strong style="color:{C["ink"]}">\1</strong>', s)
    # Placeholders Eva must confirm: highlighted so nobody sends them by mistake.
    return re.sub(r"⟦(.+?)⟧", r'<span style="background:#FFF1A8">⟦\1⟧</span>', s)


def block(kind, val):
    if kind == "p":
        return f'<p style="{P}">{inline(val)}</p>'
    if kind == "h":
        return (f'<p style="margin:26px 0 8px;font-family:{C["serif"]};font-size:22px;line-height:1.3;'
                f'font-weight:bold;color:{C["ink"]}">{inline(val)}</p>')
    if kind == "list":
        rows = "".join(
            f'<tr><td width="20" valign="top" style="font-family:{C["sans"]};font-size:17px;line-height:1.65;color:{C["tomato"]}">•</td>'
            f'<td style="font-family:{C["sans"]};font-size:17px;line-height:1.65;color:{C["body"]};padding:0 0 6px">{inline(x)}</td></tr>'
            for x in val)
        return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 18px">{rows}</table>'
    if kind == "parts":
        rows = "".join(
            f'<tr><td style="padding:16px 20px;{"border-top:1px solid #C9D9E3;" if i else ""}">'
            f'<p style="margin:0 0 4px;font-family:{C["sans"]};font-size:15px;font-weight:bold;color:{C["tomato"]}">{inline(t)}</p>'
            f'<p style="margin:0;font-family:{C["sans"]};font-size:16px;line-height:1.6;color:{C["body"]}">{inline(d)}</p></td></tr>'
            for i, (t, d) in enumerate(val))
        return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
                f'style="margin:4px 0 24px;background:{C["sky"]};border-radius:12px">{rows}</table>')
    if kind == "button":
        return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:6px 0 26px"><tr>'
                f'<td style="border-radius:10px;background:{C["tomato"]}"><a href="{URL}" style="display:inline-block;padding:16px 30px;'
                f'font-family:{C["sans"]};font-size:17px;font-weight:bold;color:#ffffff;text-decoration:none;border-radius:10px">'
                f'{html.escape(val)}</a></td></tr></table>')
    if kind == "note":
        return (f'<p style="margin:6px 0 24px;padding:14px 18px;background:{C["sky_soft"]};border-left:4px solid {C["slate"]};'
                f'border-radius:8px;font-family:{C["sans"]};font-size:16px;line-height:1.6;color:{C["ink"]}">{inline(val)}</p>')
    if kind == "sign":
        return (f'<p style="margin:8px 0 6px;font-family:{C["sans"]};font-size:17px;line-height:1.65;color:{C["body"]}">{inline(val)}</p>'
                f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 22px"><tr>'
                f'<td valign="middle" style="padding-right:14px"><img src="{IMG}eva-sq.jpg" width="56" height="56" alt="Eva" '
                f'style="display:block;width:56px;height:56px;border-radius:50%;border:2px solid {C["sky"]}"></td>'
                f'<td valign="middle" style="font-family:{C["serif"]};font-size:15px;line-height:1.4;color:{C["muted"]}">'
                f'<span style="font-size:24px;font-style:italic;color:{C["tomato"]}">Eva</span><br>Eva Grefstad Knudsen · Saint Jeannet</td></tr></table>')
    if kind == "ps":
        return (f'<p style="margin:0 0 8px;padding-top:16px;border-top:1px solid {C["hair"]};font-family:{C["sans"]};'
                f'font-size:15px;line-height:1.6;color:{C["muted"]}"><strong style="color:{C["ink"]}">P.S.</strong> {inline(val)}</p>')
    raise ValueError(kind)


def fragment(e):
    img, alt = e["hero"]
    body = "".join(block(k, v) for k, v in e["body"])
    filler = "&#847;&zwnj;&nbsp;" * 30
    return f"""<!-- Kajabi: lim inn i en Custom Code-blokk. {e['id']} | Emne: {html.escape(e['subject'])} | Fornavn-tag: {{{{ first_name }}}} -->
<div style="display:none;max-height:0;overflow:hidden;opacity:0;mso-hide:all">{html.escape(e['preview'])}{filler}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:{C['outer']}">
<tr><td align="center" style="padding:24px 10px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:600px;background:{C['card']};border-radius:16px;overflow:hidden">
<tr><td style="background:{C['slate']};padding:10px 20px;text-align:center;font-family:{C['sans']};font-size:11px;font-weight:bold;letter-spacing:3px;text-transform:uppercase;color:#ffffff">Gratis video + live spørretime · januar</td></tr>
<tr><td style="padding:18px 28px 16px;text-align:center;border-bottom:1px solid {C['hair']}"><span style="font-family:{C['serif']};font-size:25px;font-weight:bold;color:{C['ink']}">Eva i Provence</span><br><span style="font-family:{C['sans']};font-size:10px;font-weight:bold;letter-spacing:3px;text-transform:uppercase;color:{C['tomato']}">Middelhavsmagi</span></td></tr>
<tr><td style="padding:0"><img src="{IMG}{img}" width="600" alt="{html.escape(alt)}" style="display:block;width:100%;max-width:600px;height:auto"></td></tr>
<tr><td style="padding:30px 28px 18px">{body}</td></tr>
<tr><td style="padding:20px 28px;background:{C['sky']};text-align:center;font-family:{C['sans']};font-size:12px;line-height:1.6;color:{C['muted']}">
<span style="font-family:{C['serif']};font-size:17px;color:{C['ink']}">Eva i Provence</span><br>Saint Jeannet, Frankrike · eva@evaiprovence.no</td></tr>
</table></td></tr></table>"""


PAGE_CSS = """body{margin:0;font-family:Helvetica,Arial,sans-serif;background:#F6F8FA;color:#22323D}
.top{background:#fff;border-bottom:1px solid #E2E8EC;padding:14px 20px}.top a{color:#A8382E;font-weight:bold;text-decoration:none}
.wrap{max-width:760px;margin:0 auto;padding:20px}
.meta{background:#fff;border:1px solid #E2E8EC;border-radius:12px;padding:14px 18px;margin:0 0 18px;font-size:15px;line-height:1.6}
.copy{margin-top:10px;padding:10px 18px;border:0;border-radius:999px;background:#C8473B;color:#fff;font:bold 15px/1.2 inherit;cursor:pointer}
.copy:hover{background:#A8382E}.copy.done{background:#4F6B7D}
table.list{width:100%;border-collapse:collapse;background:#fff;border:1px solid #E2E8EC;border-radius:12px;overflow:hidden}
table.list td,table.list th{padding:12px 14px;border-top:1px solid #E2E8EC;text-align:left;font-size:15px}table.list th{border-top:0;background:#EEF4F8}
table.list a{color:#A8382E;font-weight:bold}.warn{background:#FFF1A8;padding:2px 4px}"""

COPY_JS = """document.querySelector('[data-copy]').addEventListener('click',function(){var b=this,t=document.getElementById('kajabi-html').value;
function ok(){b.textContent='Kopiert ✓';b.classList.add('done');setTimeout(function(){b.textContent='Kopier Kajabi-HTML';b.classList.remove('done');},2000);}
if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok);}else{var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove();ok();}});"""


def head(title):
    return (f'<!doctype html><html lang="no"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="robots" content="noindex, nofollow"><title>{html.escape(title)}</title><style>{PAGE_CSS}</style></head><body>')


def main():
    rows = []
    for e in EMAILS:
        frag = fragment(e)
        (OUT / f"{e['id']}.kajabi.html").write_text(frag, encoding="utf-8")
        page = (head(f"{e['id']} · {e['subject']}")
                + '<div class="top"><a href="index.html">← Alle e-poster</a></div><div class="wrap"><div class="meta">'
                + f"<div><strong>{e['id']}</strong> · {html.escape(e['send'])} · {html.escape(e['to'])}</div>"
                + f"<div><strong>Emne:</strong> {html.escape(e['subject'])}</div><div><strong>Emne B:</strong> {html.escape(e['subject_b'])}</div>"
                + f"<div><strong>Forhåndsvisning:</strong> {html.escape(e['preview'])}</div>"
                + ('<div><span class="warn">Gult = Eva må bekrefte før sending.</span></div>' if "⟦" in frag else "")
                + f'<button class="copy" type="button" data-copy>Kopier Kajabi-HTML</button><textarea id="kajabi-html" hidden>{html.escape(frag)}</textarea></div>'
                + frag + f"</div><script>{COPY_JS}</script></body></html>")
        (OUT / f"{e['id']}.html").write_text(page, encoding="utf-8")
        rows.append(f"<tr><td><a href=\"{e['id']}.html\">{e['id']}</a></td><td>{html.escape(e['send'])}</td>"
                    f"<td>{html.escape(e['to'])}</td><td>{html.escape(e['subject'])}</td></tr>")
    index = (head("Invitasjoner januar 2027") + '<div class="top"><a href="../index.html">← Kampanjeplanen</a> &nbsp; <a href="../registrering.html">Påmeldingssiden →</a></div><div class="wrap">'
             + "<h1>Invitasjoner januar 2027</h1><p>Klikk en e-post for forhåndsvisning. Hver side har en «Kopier Kajabi-HTML»-knapp: "
             + "lim inn i en Custom Code-blokk i Kajabi. Alle tider er norsk tid. Samme e-post går til både påmeldte og ikke påmeldte.</p>"
             + '<table class="list"><tr><th>#</th><th>Sendes</th><th>Mottakere</th><th>Emne</th></tr>' + "".join(rows) + "</table></div></body></html>")
    (OUT / "index.html").write_text(index, encoding="utf-8")
    print("built", len(EMAILS), "emails")


if __name__ == "__main__":
    main()
