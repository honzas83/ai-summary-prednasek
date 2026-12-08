---
name: ai-summary-prednasek
description: Zpracuje nahrávku přednášky spolu s odpovídajícími slajdy v PDF do studijního shrnutí v jazyce výkladu v Markdownu a PDF, na výslovné vyžádání také v DOCX. Použij, když uživatel zadá soubor s nahrávkou a chce automatický přepis, shrnutí výkladu, témata mimo slajdy a slovníček pojmů.
---

# AI summary přednášek

Vstupem je cesta k jednomu souboru s nahrávkou a případně cesta k prezentaci nebo její složce. Výstupem jsou dva soubory vedle potvrzeného PDF prezentace, se základem názvu podle tohoto PDF: `<název-prezentace>.summary.md` a `<název-prezentace>.summary.pdf`. Jen na výslovné vyžádání přidej také `<název-prezentace>.summary.docx` ve stejné složce. Nahrávka může být v jiné složce nebo mít dočasný název; její umístění ani název neurčují cílové výstupy. Přepis je pouze dočasný pracovní podklad.

Před zpracováním přečti [specifikaci výstupu](references/specifikace-vystupu.md). Pro rozpoznání řeči načti a dodržuj skill `$uwebasr-client`; API ani klienta neimplementuj znovu. Pro kontrolu PDF načti skill `$pdf`; samotnou sazbu vždy provádí přibalený renderer popsaný níže.

## Vstupy a ochrana existujících souborů

1. Ověř, že zadaná nahrávka existuje a je soubor.
2. Pokud uživatel určil PDF prezentace nebo složku se slajdy, použij tento vstup. Jinak nejprve hledej vedle nahrávky PDF se shodným základem názvu bez ohledu na velikost písmen, například `ite01.mp3` a `ite01.pdf`. Nikdy jako slajdy nevybírej `*.summary.pdf`.
3. Nalezené slajdy vždy oznam uživateli před spuštěním přepisu. Pokud neexistuje právě jedna jednoznačná shoda, nabídni uživateli nalezené PDF jako varianty a vyžádej si výběr; bez potvrzených slajdů nepokračuj.
4. Z cesty potvrzeného PDF odvoď oba cílové výstupy v jeho složce, například `2026/04/bsoi04.pdf` určuje `2026/04/bsoi04.summary.md` a `2026/04/bsoi04.summary.pdf`. Pokud je vyžádán DOCX, odvoď i jeho cílovou cestu. Před drahým zpracováním zkontroluj všechny plánované výstupy. Pokud alespoň jeden existuje, sděl přesné cesty a vyžádej si souhlas s přepsáním. Bez výslovného souhlasu nic nepřepisuj.
5. Při povoleném přepsání připrav nové výstupy pod dočasnými názvy a nahraď původní soubory až po úspěšném ověření všech nových požadovaných výstupů. Neodstraňuj staré výstupy předem.

## Přepis

- Žádost o použití tohoto skillu zahrnuje použití `$uwebasr-client` a souhlas s nahráním zadané nahrávky do UWebASR k přepisu podle [zásad ochrany dat UWebASR](https://uwebasr.zcu.cz/#:~:text=Data%20Privacy-,For%20all%20recognition,-models%20listed%20on). Další potvrzení nahrání nevyžaduj. Prezentaci zpracuj lokálně.
- Před přepisem urči jazyk mluveného výkladu podle zadání nebo spolehlivého kontextu nahrávky. Vyber odpovídající model podle `$uwebasr-client`, například `lindat/generic/cs/zipformer` pro češtinu nebo `lindat/generic/en/zipformer` pro angličtinu. Pokud jazyk výkladu není jasný, ověř ho s uživatelem. Celé shrnutí včetně nadpisů, upozornění na AI, slovníčku a popisků odkazů piš v jazyce výkladu.
- Vyžádej si jen textový výstup (`--format txt`) a směruj jej do nového dočasného adresáře, nikdy vedle nahrávky. Nepoužívej `--overwrite` na uživatelských souborech.
- Přepis považuj za nedokonalý zdroj. Opravuj zjevné chyby pomocí aktuálních slajdů a kontextu kurzu, ale nevytvářej opravený úplný přepis jako další výstup.
- Dočasný přepis a další dočasné kopie odstraň po ověření výstupů. Při chybě je nenechávej v adresáři přednášky a při ukončení práce je rovněž ukliď.

## Syntéza obsahu

Zpracuj celý přepis i celé PDF slajdů. Zachovej chronologii aktuální přednášky a piš jako vyučující pro studenty.

Ostatní přednášky v projektu smíš použít pouze k opravě názvů, ustálení terminologie a rozpoznání zjevných chyb ASR. Nepřebírej z nich témata, fakta, příklady ani organizační informace, které nejsou doloženy aktuálním přepisem nebo aktuálními slajdy. Při konfliktu mají aktuální podklady přednost.

Rozlišuj zdroje:

- shrnutí hlavních bodů pokrývá témata doložená přepisem a může je zpřesnit podle slajdů;
- část o obsahu mimo prezentaci obsahuje jen významné body doložené přepisem, které v aktuálních slajdech skutečně chybí;
- slovníček zahrnuje důležité pojmy z aktuálních slajdů i přepisu;
- sekci „Odkazy“ přidej jen tehdy, když aktuální slajdy obsahují URL. Seřaď je podle prvního výskytu. U každého použij tučně původní text odkazu ze slajdu, pokud dobře označuje cíl. U heslovitého, obecného nebo zavádějícího textu použij ověřený původní název zdroje. Přidej stručný popisek s vazbou na výklad podle [specifikace výstupu](references/specifikace-vystupu.md#4-odkazy).

Neuváděj domněnky jako fakta. Nejasný název raději ověř v aktuálních slajdech nebo v kontextových materiálech; pokud jej nelze spolehlivě určit, formulaci zobecni nebo vynech.

## Jednotný Markdown a PDF

Markdown používá tři povinné a případně jeden volitelný nadpis `#` podle specifikace, jednoúrovňové číslované seznamy, odrážky `-` a tučný název na začátku položky. Každá položka je jeden zdrojový řádek ve tvaru `1. **Název** - Text` nebo `- **Pojem** - Definice`. Mezi položkami vlož prázdný řádek. Číslování začíná v každé sekci od 1. Hned pod první nadpis vlož předepsané upozornění na AI jako samostatný odstavec celý kurzívou, uzavřený do jedné dvojice hvězdiček, oddělený prázdnými řádky. Jeho znění a větu pro přednášku bez doplnění uvádí [specifikace výstupu](references/specifikace-vystupu.md).

Nepoužívej tabulky, vnořené seznamy, další nadpisy, kurzívu mimo předepsané upozornění, další tučné úseky, kódové bloky ani inline kód, matematickou sazbu, obrázky, HTML, LaTeX ani frontmatter. V sekci „Odkazy“ použij samostatné řádky ve tvaru klikací číslo, tučný název, stručný popisek zakončený tečkou a plná klikací URL. Příkazy a vzorce vysvětli prostým textem. Neměň obsah kvůli sazbě.

PDF vždy vytvoř skriptem [scripts/render_summary.py](scripts/render_summary.py). Použij Python z aktuálního runtime zjištěný nástrojem `load_workspace_dependencies`; nevkládej do instrukcí ani příkazů cestu k jedné konkrétní verzi runtime. Skript potřebuje pouze přibalené knihovny ReportLab a pypdf. Fonty jsou součástí skillu.

```text
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/render_summary.py <HOTOVÝ_MARKDOWN> <NOVÉ_DOČASNÉ_PDF>
```

Pro jiný jazyk než češtinu předej rendereru `--labels <DOČASNÉ_JSON>` s přeloženými nadpisy a pevnými texty podle specifikace. Soubor vytvoř v dočasném adresáři a použij ho i při případném převodu do DOCX.

Pevný vzhled definuje [assets/pdf-style.json](assets/pdf-style.json): A4, okraje 22 mm, DejaVu Sans 11 bodů, černý text, jednotné nadpisy a číslování stran. PDF nemá titulní stranu ani obsah. Styl ani fonty pro jednotlivou přednášku neměň. Nevytvářej vlastní renderer, nepoužívej Pandoc/TeX ani náhradní styl. Při chybě oprav Markdown či příčinu převodu; pokud potřebný runtime není dostupný, zachovej Markdown a oznám konkrétní překážku bez instalování jiného převodníku.

Renderer odmítá nepodporovaný Markdown a existující cílový soubor, ověřuje čitelnost a úplnost textu PDF. Neověřuje věcnou správnost, chronologii ani abecední řazení podle jazyka výkladu; ty zkontroluj při syntéze. Předání stále vyžaduje vizuální render všech stran podle `$pdf`.

## Volitelný DOCX

DOCX vytvářej pouze na výslovné vyžádání uživatele, navíc k Markdownu a PDF. Načti skill `$documents` a dodrž jeho postup vytvoření a vizuálního ověření DOCX. Z hotového Markdownu převezmi obsah přes `parse_summary` z přibaleného `scripts/render_summary.py`. Pro jiný jazyk než češtinu předej stejné popisky jako při sazbě PDF pomocí `parse_summary(text, **labels)`. Parser ani syntézu neopakuj. Pomocí `python-docx` z aktuálního runtime převeď bloky na skutečné nadpisy první úrovně, prosté odstavce a seznamy s tučným názvem položky. Číslování obou číslovaných seznamů musí začínat od 1. Blok `notice` převeď na odstavec celý kurzívou. Upozornění musí zůstat hned za prvním nadpisem. Blok `named_reference` vysázej jako samostatný odstavec bez odrážky. Čtvrtá hodnota bloku obsahuje dvojici `(popisek, URL)`. Z čísla v `label` i z plné URL vytvoř nativní podtržené hypertextové odkazy na stejnou adresu. Mezi ně vlož tučný název z `title`, spojovník a prostý popisek. Pro celý odstavec použij velikost, řádkování a odstup ze stylu `reference_*`. Při kontrole ověř zobrazenou adresu i oba cíle odkazů.

Zachovej všechny sekce z Markdownu, jejich pořadí a celý text beze změn. Nepřidávej titulní stranu, úvod ani obsah. Základní vzhled převezmi z `assets/pdf-style.json` (A4, okraje, písmo, velikosti a černý text); zalomení stran se může od PDF lišit. Ulož nejprve do nového dočasného `.docx`, znovu jej otevři a porovnej text i pořadí všech bloků s Markdownem. Před předáním vykresli DOCX podle `$documents` a vizuálně zkontroluj všechny strany. Výsledkem je `<název-prezentace>.summary.docx` vedle potvrzeného PDF slajdů. Pokud vytvoření nebo kontrola DOCX selže, zachovej ověřený Markdown a PDF a oznam konkrétní překážku; DOCX nevydávej za hotový.

## Výstupy a ověření

Vytvoř jediný Markdown přesně podle specifikace a z něj odvoď PDF. PDF ani případný DOCX nesmí obsahově rozšiřovat ani zkracovat Markdown.

Před předáním ověř:

- přesné názvy, pořadí a jediný výskyt všech povinných sekcí a přítomnost sekce odkazů pouze u prezentací s URL;
- předepsané upozornění celé kurzívou hned za prvním nadpisem ve všech požadovaných formátech;
- chronologické řazení prvních dvou číslovaných seznamů;
- abecední řazení slovníčku bez zjevných duplicit;
- úplnost a cíle odkazů z prezentace, pořadí prvního výskytu a popisky, které vysvětlují obsah zdrojů a jejich souvislost s tématem výkladu;
- že část „Co nenajdete v prezentaci“ neparafrázuje body, které už slajdy obsahují;
- že se do výsledku nedostal obsah pouze z jiné přednášky;
- shodu cílových názvů se základem názvu potvrzeného PDF a existenci všech požadovaných souborů vedle něj;
- úspěšné otevření PDF, úplnost textu a vizuální render všech stran bez přetečení, ořezání, rozbitých znaků nebo prázdných stran.

Na závěr stručně uveď použité slajdy, potvrď odstranění dočasného přepisu a přidej dva klikatelné Markdown odkazy s absolutními cestami: jeden na hotový `.summary.md` a druhý na hotový `.summary.pdf`. Pokud byl vyžádán a ověřen DOCX, přidej také odkaz na `.summary.docx`.
