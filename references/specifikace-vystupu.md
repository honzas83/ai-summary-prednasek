# Specifikace studijního shrnutí

Výstup je čistý Markdown v jazyce výkladu v UTF-8 bez YAML frontmatteru, titulní strany, úvodu, závěru a poznámek o procesu kromě níže předepsaného upozornění na AI. Použij první tři níže uvedené nadpisy první úrovně v předepsaném pořadí. Čtvrtý nadpis přidej jen u prezentace s URL. České ukázky vymezují význam a strukturu pro všechny jazyky.

## 1. Shrnutí hlavních bodů

```markdown
# Shrnutí hlavních bodů

*Upozornění: Tento dokument byl vytvořen s podporou umělé inteligence na základě slajdů a výkladu vyučujícího. Může obsahovat chyby nebo nepřesnosti. Bez doprovodných slajdů mohou být některé části nejasné nebo zavádějící.*

1. **Název tématu** - Souvislé a věcně úplné vysvětlení tématu pro studenty.

2. **Další téma** - Vysvětlení v pořadí, v jakém zaznělo na přednášce.
```

- Hned za první nadpis vlož upozornění z ukázky v jazyce výkladu jako jeden odstavec celý kurzívou, uzavřený do jedné dvojice hvězdiček podle ukázky. Uveď je právě jednou, před první položkou seznamu.
- Použij číslovaný seznam.
- Zahrň všechna podstatná témata aktuálního výkladu, ne každou odbočku nebo výplňovou větu.
- Každý bod začíná krátkým tučně formátovaným pojmem nebo názvem tématu.
- Dodrž chronologii přepisu. Slajdy slouží ke zpřesnění, nikoli k přeuspořádání podle jejich obsahu.
- Piš jako vyučující pro studenty, jasně a bez metakomentářů.

## 2. Co nenajdete v prezentaci

```markdown
# Co nenajdete v prezentaci

1. **Doplňující téma** - Podstatná informace z výkladu, která v aktuálních slajdech není.
```

- Použij číslovaný seznam a chronologii přepisu.
- Porovnávej s celým aktuálním PDF, nejen s názvy slajdů.
- Za chybějící nepovažuj pouhé rozvedení, příklad nebo jiné slovní vyjádření téhož bodu ze slajdů, pokud nepřináší významnou novou informaci.
- Nezahrnuj drobnou konverzaci, přeřeknutí ani osobní údaje studentů.
- Pokud žádný významný bod mimo slajdy není, napiš pod nadpis v jazyce výkladu větu odpovídající českému znění `V přednášce nezazněla žádná významná témata nad rámec prezentace.`

## 3. Důležité pojmy

```markdown
# Důležité pojmy

- **API (Application Programming Interface)** - Stručná definice pojmu v kontextu přednášky.

- **Další pojem** - Srozumitelná a samostatně použitelná definice.
```

- Použij odrážkový seznam.
- Seznam má být vyčerpávající pro aktuální slajdy a důležitý obsah aktuálního výkladu.
- Řaď abecedně podle zobrazeného názvu nebo zkratky podle pravidel jazyka výkladu. Nerozlišuj velikost písmen.
- Každý pojem uveď jednou. Synonyma a zkratky sluč, pokud tím neutrpí dohledatelnost.
- Definice mají být stručné, samostatně srozumitelné a odpovídat významu použitému v přednášce.

## 4. Odkazy

```markdown
# Odkazy

[[1]](<https://example.com/api/v1>) **API Reference v1** - Referenční dokumentace s příklady autentizace a chybových odpovědí z výkladu o REST. <https://example.com/api/v1>

[[2]](<https://example.org/data>) **Hourly Energy Consumption** - Ukázková data o spotřebě energie pro cvičení o agregaci po hodinách. <https://example.org/data>
```

- Projdi celé PDF prezentace včetně viditelných URL a cílů klikacích odkazů na slajdech.
- Každou URL uveď jednou v pořadí prvního výskytu na slajdech. Na stejném slajdu použij běžné pořadí čtení.
- Každý odkaz zapiš na jeden zdrojový řádek jako `[[1]](<URL>) **Název** - Popisek. <URL>` Použij stejnou úplnou adresu včetně parametrů a fragmentu pro klikací číslo i viditelnou URL. Popisek ukonči tečkou a před URL vlož jednu mezeru. Mezi položkami nech v Markdownu prázdný řádek.
- Jako tučný název použij původní text, pod kterým byl odkaz ve slajdech, pokud dobře vystihuje cíl. Pokud je text jen heslo, obecné „zde“, surová URL, nebo jinak nereprezentativní, použij původní název cílového článku, stránky, projektu nebo jiného zdroje, ověřený z podkladů či metadat. Pokud jej nelze ověřit, použij stručné označení doložené slajdy. Původní názvy nepřekládej.
- Popisek má dát smysl i bez slajdu. Pojmenuj konkrétní dokument, studii, repozitář nebo jiný zdroj, stručně řekni, co čtenář v cíli najde, a pokud to podklady objasňují, připoj vazbu k tématu výkladu. U studie samotní autoři a rok nestačí. Použij dostupný název nebo téma podle slajdu, přepisu či ověřených metadat zdroje. Když podklady poskytují pouze omezený kontext, popiš doloženou souvislost se slajdem.
- Pokud odkaz přímo doplňuje konkrétní bod ve shrnutí, můžeš za příslušnou větu přidat jeho číslo, například `[2]`. Číslo musí odpovídat položce v sekci odkazů.
- Pokud prezentace neobsahuje žádné URL, vynech celou sekci včetně nadpisu.

## Jazyk a typografie

- Dodržuj pravopis jazyka výkladu včetně diakritiky.
- Názvy produktů, protokolů a zkratky zachovej v oficiálním zápisu.
- Mezi tučným názvem a vysvětlením používej běžný spojovník `-`.
- Mimo sekci „Odkazy“ uváděj citace, zdrojové značky, časové kódy a odkazy jen tehdy, když jsou důležitou součástí probíraného obsahu.
- Všechen text patří do některé z předepsaných sekcí.

## Povolené prvky Markdownu

- Pouze předepsané nadpisy první úrovně ve stanoveném pořadí.
- První dvě sekce používají jednoúrovňové číslované seznamy od 1, třetí odrážky `-` a čtvrtá samostatné řádky s klikacími čísly.
- Každá položka seznamu zabírá jeden zdrojový řádek a má přesný tvar `1. **Název** - Text` nebo `- **Pojem** - Definice`. Vysvětlení je prostý text, bez dalšího formátování.
- Mezi položkami a za nadpisy je prázdný řádek. Výjimkami ze seznamového obsahu jsou předepsané upozornění za prvním nadpisem a předepsaná věta pro přednášku bez doplnění. Tyto odstavce odděl prázdnými řádky.
- Nepoužívej další nadpisy, tabulky, vnořené seznamy, kurzívu mimo předepsané upozornění, další tučné úseky, inline kód, kódové bloky, obrázky, HTML, LaTeX, matematickou sazbu, ani frontmatter. Markdown odkazy používej v sekci „Odkazy“ pro klikací čísla i viditelné URL.
- Rezervované znaky pro nepovolené formátování (`*`, `_`, zpětný apostrof, `$`, `<`, `>`, `|` a zpětné lomítko) nepiš do názvů ani vysvětlení. V sekci „Odkazy“ jsou znaky jako podtržítko nebo dolar povolené uvnitř samotné URL. Mimo URL jsou hvězdičky povolené pouze ve vyznačení úvodního tučného názvu a kurzívy celého předepsaného upozornění. Například příkaz iptables -L piš prostě a nerovnost vyjádři slovně.

## PDF

PDF vzniká výhradně skriptem `scripts/render_summary.py` z hotového Markdownu. Pevnou sazbu určuje `assets/pdf-style.json` a přibalené fonty DejaVu Sans: A4, okraje 22 mm, základní písmo 11 bodů, řádkování 15 bodů, černý text a číslování stran. Zachovej všechny sekce z Markdownu, seznamy a tučné názvy. Odkazy vysázej základním řezem v 9 bodech s řádkováním 12 bodů a mezerou 3 body za položkou. Číslo a plná URL jsou podtržené a klikací. Název je tučný. Nepřidávej vlastní styl ani náhradní převodník.

Při českém výkladu použij texty z ukázek přesně. U ostatních jazyků přelož nadpisy, celé upozornění na AI a větu pro přednášku bez doplnění. Stejná znění předej rendereru volbou `--labels` s dočasným JSON souborem v UTF-8. Klíč `headings` obsahuje čtyři přeložené názvy ve stanoveném pořadí, bez značky `#`, i když se čtvrtá sekce vynechává. Klíče `ai_notice` a `empty_extra` obsahují příslušné přeložené texty bez Markdown značek.

Skript ověřuje formát vstupu, čitelnost PDF, přítomnost textu ve správném pořadí a cíle klikacích odkazů. Úplnost obsahu a vzhled všech stran dále ověř podle skillu `$pdf`. Změny společného vzhledu patří do skillu, ne do jednotlivého běhu.

## Volitelný DOCX

Pouze na výslovné vyžádání vzniká navíc `<název-prezentace>.summary.docx`. Obsahově se shoduje s Markdownem a PDF včetně celého upozornění kurzívou hned za prvním nadpisem. Zachovej skutečné styly nadpisů, seznamy a tučné názvy; číslování každé sekce začíná od 1. Použij stejný základní vzhled jako v PDF, bez požadavku na shodné zalomení stran. Postup vytvoření a povinné kontroly uvádí část „Volitelný DOCX“ v `SKILL.md`.
