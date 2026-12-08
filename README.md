# AI summary přednášek

Codex skill pro automatické zpracování nahrané přednášky a odpovídajících slajdů do studijního shrnutí v Markdownu a PDF, na výslovné vyžádání také v DOCX.

Skill:

- použije zadanou prezentaci nebo vyhledá slajdy se stejným názvem jako nahrávka;
- upozorní na nalezenou dvojici a při nejednoznačnosti nabídne výběr;
- přepíše nahrávku odpovídajícím jazykovým modelem pomocí [UWebASR](https://github.com/honzas83/uwebasr-skill);
- připraví shrnutí v jazyce výkladu včetně témat mimo prezentaci a abecedního slovníčku. Pokud slajdy obsahují odkazy, zahrne je také.
- vytvoří `<název-prezentace>.summary.md` a `<název-prezentace>.summary.pdf` vedle PDF prezentace;
- nepřepíše existující výstupy bez potvrzení;
- po úspěšném zpracování odstraní dočasný přepis.

## Požadavky

- Codex s podporou skills.
- Nainstalovaný skill [uwebasr-client](https://github.com/honzas83/uwebasr-skill).
- Runtime Codexu s Pythonem, ReportLabem a pypdf pro převod; PDF skill a Poppler pro vizuální kontrolu. Pandoc, TeX ani systémové fonty nejsou potřeba.
- Připojení k internetu během rozpoznávání řeči službou UWebASR.

## Instalace do Codexu

Nejjednodušší je požádat Codex o instalaci z GitHubu:

```text
Použij $skill-installer a nainstaluj skill z https://github.com/honzas83/ai-summary-prednasek.
```

Stejným způsobem lze doinstalovat požadovaný UWebASR skill:

```text
Použij $skill-installer a nainstaluj skill z https://github.com/honzas83/uwebasr-skill.
```

Pro ruční uživatelskou instalaci naklonujte oba repozitáře do adresáře se skills:

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/honzas83/ai-summary-prednasek.git ~/.agents/skills/ai-summary-prednasek
git clone https://github.com/honzas83/uwebasr-skill.git ~/.agents/skills/uwebasr-skill
```

Codex změny obvykle rozpozná automaticky. Pokud se skill v nabídce neobjeví, restartujte Codex.

## Příklad použití

Nahrávka může být uložená dočasně v jiné složce než slajdy:

```text
~/tmp/nahravka.mp3
2026/01/ite01.pdf
```

V Codexu zadejte:

```text
Použij $ai-summary-prednasek na ~/tmp/nahravka.mp3 a slajdy 2026/01/ite01.pdf.
```

Po dokončení vzniknou:

```text
2026/01/ite01.summary.md
2026/01/ite01.summary.pdf
```

Výstupní složka a základ názvů se vždy odvozují od potvrzeného PDF prezentace, nikoli od nahrávky. Skill na konci odpovědi přidá klikatelné odkazy na oba výsledné soubory.

Žádost o použití skillu zahrnuje souhlas s odesláním nahrávky do UWebASR k přepisu. [Zásady ochrany dat UWebASR](https://uwebasr.zcu.cz/#:~:text=Data%20Privacy-,For%20all%20recognition,-models%20listed%20on)

Model se vybírá podle jazyka výkladu, například `lindat/generic/en/zipformer` pro angličtinu. Jazyk lze uvést přímo v požadavku.

```text
Použij $ai-summary-prednasek na recordings/lecture01.mp3. Přednáška je v angličtině.
```

## Struktura výstupu

Markdown obsahuje tři povinné části a podle obsahu slajdů čtvrtou.

1. `Shrnutí hlavních bodů`
2. `Co nenajdete v prezentaci`
3. `Důležité pojmy`
4. `Odkazy` pouze u prezentací, které obsahují URL. Za klikacím číslem následuje tučný název ze slajdů nebo původní název zdroje, stručný popisek a plná klikací URL. Pořadí odpovídá prvnímu výskytu na slajdech. V PDF mají položky odkazů velikost 9 bodů.

Názvy sekcí, jejich obsah a upozornění na AI jsou v jazyce výkladu. Hned za prvním nadpisem je kurzívou upozornění na použití AI, možné chyby a potřebu doprovodných slajdů. Na výslovné vyžádání vzniká navíc `<název-prezentace>.summary.docx` se stejným obsahem; jeho vytvoření a vizuální ověření zajišťuje skill `$documents`.

Ostatní přednášky v projektu slouží pouze ke kontrole terminologie a opravě zjevných chyb přepisu. Do shrnutí se nesmí dostat obsah, který není doložen aktuální nahrávkou nebo aktuálními slajdy.

## Jednotná sazba bez dalších instalací

Všechny přednášky používají jediný renderer `scripts/render_summary.py`, společný styl `assets/pdf-style.json` a přibalené fonty DejaVu Sans. PDF má A4, okraje 22 mm, černý text, základní písmo 11 bodů a čísla stran, bez titulní strany a obsahu. Licence fontů je v `assets/fonts/LICENSE.txt`.

Použijte Python poskytovaný nástrojem Codex `load_workspace_dependencies`:

```text
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/render_summary.py prednaska.summary.md nove-summary.pdf
```

Pro jiný jazyk než češtinu předejte volbou `--labels` dočasný JSON s přeloženými nadpisy a pevnými texty podle specifikace.

Skript odmítne existující cílový soubor. Pro povolenou náhradu nejprve vytvořte a vizuálně ověřte nové PDF pod dočasným názvem. Při chybě převodu nevzniká alternativně stylovaný dokument.

Markdown má omezený formát: předepsané nadpisy, číslované seznamy či odrážky a pouze úvodní tučný název položky a kurzívu předepsaného upozornění. Každá položka zabírá jeden zdrojový řádek. Sekce odkazů používá samostatné řádky s klikacím číslem, tučným názvem, popiskem a plnou klikací URL. Přesná pravidla uvádí [specifikace výstupu](references/specifikace-vystupu.md).

Renderer lze ověřit pomocí standardního unittest ze stejného runtime:

```text
<RUNTIME_PYTHON> -m unittest discover -s tests -v
```
