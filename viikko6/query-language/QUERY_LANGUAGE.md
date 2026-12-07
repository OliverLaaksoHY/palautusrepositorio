# Kyselykieli

Tämä dokumentti kuvaa `viikko6/query-language`-projektin merkkijonopohjaisen
kyselykielen sekä sen toteutuksen. Kysely merkkijonosta käännöksen matcheriksi
tekee `src/query_parser.py`-tiedoston funktio `parse`.

```python
from query_parser import parse

matcher = parse("team = NYR and goals >= 10 and goals < 20")

for player in stats.matches(matcher):
    print(player)
```

Tulos on sama kuin vastaavalla `QueryBuilder`-ketjulla rakennetulla matcherilla.
Parser ei siis sisällä omaa matcher-logiikkaa, vaan käyttää aina olemassa olevaa
`QueryBuilder`-luokkaa.

## Syntaksi

| Ehto | Merkitys | Esimerkki |
| --- | --- | --- |
| `team = XXX` | Pelaaja pelaa joukkueessa `XXX`. | `team = NYR` |
| `<attribuutti> >= <luku>` | Attribuutin arvo on vähintään annettu luku. | `goals >= 10` |
| `<attribuutti> < <luku>` | Attribuutin arvo on pienempi kuin annettu luku. | `goals < 20` |
| `ehto and ehto` | Molempien ehtojen täytyy olla tosia. | `team = NYR and goals >= 10` |
| `ehto or ehto` | Riittää, että toinen ehdoista on tosi. | `team = NYR or team = EDM` |

`and` sitoo vahvemmin kuin `or`. Tämä tarkoittaa, että kysely

```text
team = PHI and assists >= 10 and goals < 10 or team = EDM and points >= 50
```

tulkitaan muodossa

```text
(team = PHI and assists >= 10 and goals < 10) or (team = EDM and points >= 50)
```

eikä esimerkiksi muodossa, jossa `or` katkaisisi lausekkeen keskeltä.

Attribuutit ovat pelaajan kenttiä, joita `matchers.py` lukee `getattr`-kutsulla.
Käytettävissä ovat siis ainakin `goals`, `assists` ja laskettu `points`.
Lukujen tulee olla kokonaislukuja.

### Esimerkkejä

Tehtävän 5 kysely:

```python
parse("team = NYR and goals >= 10 and goals < 20")
```

palauttaa pelaajat Alexis Lafrenière, Jonny Brodzinski ja Adam Fox.

Tehtävän 6 kysely:

```python
parse(
    "team = PHI and assists >= 10 and goals < 10 "
    "or team = EDM and points >= 50"
)
```

palauttaa vasemman haaran PHI-pelaajat ja oikean haaran EDM-pelaajat.

## Kielen rakenne

Kieli on pieni lausekekieli, joka voidaan kuvata seuraavalla kieliopilla.
Lihavoidut termit ovat kielen sanoja ja pienet kirjaimet muita tokeneita.

```text
kysely     := tai_lauseke
tai_lauseke := ja_lauseke ("or" ja_lauseke)*
ja_lauseke := ehto ("and" ehto)*
ehto       := "team" "=" JOUKKUE
            | ATTRIBUUTTI ">=" KOKONAISLUKU
            | ATTRIBUUTTI "<"  KOKONAISLUKU
```

Koska kieliopissa `or` jakaa lausekkeen isoihin osiin ja `and` vasta niiden
sisällä, `and` sitoutuu vahvemmin. Alla on esimerkkikyselyn jäsennyspuu.

```mermaid
flowchart TD
    root["or"]
    left["and"]
    right["and"]
    root --> left
    root --> right
    left --> l1["team = PHI"]
    left --> l2["assists >= 10"]
    left --> l3["goals < 10"]
    right --> r1["team = EDM"]
    right --> r2["points >= 50"]
```

## Toteutuksen rakenne

Toteutus on tiedostossa `src/query_parser.py`. Se koostuu pienistä
apufunktioista ja julkisesta `parse`-funktiosta:

- `_tokenize(query)` pilkkoo merkkijonon tokeneiksi ja hylkää tuntemattomat
  merkit.
- `_split(tokens, separator)` jakaa tokenlistan osiin annetun sanan kohdalta.
- `_to_number(token)` muuntaa luvun kokonaisluvuksi ja antaa selkeän virheen,
  jos token ei ole kokonaisluku.
- `_parse_condition(tokens, builder)` tulkitsee yhden kolmen tokenin ehdon ja
  kutsuu oikeaa `QueryBuilder`-metodia.
- `parse(query)` koordinoi vaiheet ja palauttaa valmiin matcherin.

### Käsittelyputki

```mermaid
flowchart LR
    Q["kyselymerkkijono"] --> T["_tokenize"]
    T --> O["_split tokenit sanalla or"]
    O --> G["yksi QueryBuilder per or-ryhmä"]
    G --> A["_split ryhmä sanalla and"]
    A --> C["_parse_condition"]
    C --> B["builder.build"]
    B --> M["matcher"]
```

Keskeinen idea on kaksivaiheinen jakaminen. Ensin tokenit jaetaan `or`-sanojen
kohdalta, jolloin jokainen osa vastaa yhtä `and`-ketjua. Sen jälkeen kukin
`or`-ryhmä jaetaan `and`-sanojen kohdalta yksittäisiksi ehdoiksi. Näin `and`
tulee käsiteltyä `or`-ryhmien sisällä, eli se sitoo vahvemmin.

### Ehtojen muuntaminen QueryBuilder-kutsuiksi

| Kyselyn ehto | QueryBuilder-kutsu |
| --- | --- |
| `team = NYR` | `builder.plays_in("NYR")` |
| `goals >= 10` | `builder.has_at_least(10, "goals")` |
| `goals < 20` | `builder.has_fewer_than(20, "goals")` |

Yksi `or`-ryhmä rakennetaan aina samaan `QueryBuilder`-olioon, jolloin ryhmän
ehdot yhdistyvät `and`-logiikalla. Lopuksi ryhmäkohtaiset builderit yhdistetään
`one_of`-metodilla, joka muodostaa `or`-matcherin.

```mermaid
classDiagram
    class QueryBuilder {
        +plays_in(team)
        +has_at_least(value, attr)
        +has_fewer_than(value, attr)
        +one_of(builders)
        +build()
    }
    class PlaysIn
    class HasAtLeast
    class HasFewerThan
    class And
    class Or
    class All
    QueryBuilder ..> PlaysIn : luo
    QueryBuilder ..> HasAtLeast : luo
    QueryBuilder ..> HasFewerThan : luo
    QueryBuilder ..> And : build
    QueryBuilder ..> Or : one_of
    QueryBuilder ..> All : tyhjä build
```

Parser ei siis luo matcher-luokkia suoraan. Se kutsuu vain `QueryBuilder`in
julkisia metodeja, ja `QueryBuilder` huolehtii `And`-, `Or`- ja muiden
matcher-olioiden muodostamisesta.

### Virheenkäsittely

Virheellinen kysely nostaa `ValueError`-poikkeuksen. Esimerkiksi tyhjä kysely,
puuttuva ehto `and`- tai `or`-sanan ympäriltä, tuntematon operaattori tai
ei-kokonaislukuinen raja-arvo hylätään. Testit käyvät läpi muun muassa
seuraavat virheelliset syötteet:

```text
""
"team"
"team ="
"team = NYR and"
"goals >> 10"
"goals >= ten"
"goals = 10"
"team != NYR"
"team = NYR goals >= 10"
```

## Testaus ja ajo

Testit ovat tiedostossa `src/tests/query_parser_test.py` ja ne käyttävät
`unittest.TestCase`-tyyliä. Testit kattavat yksittäiset ehdot, raja-arvot,
`and`-yhdistämisen, `or`-haarat, `and`-operaattorin etusijan sekä virheelliset
syötteet.

```bash
uv run pytest -q
uv run python src/index.py
```

`src/index.py` demonstroi merkkijonokyselyä hakemalla pelaajat NHL-tilastojen
verkko-osoitteesta. Testit eivät käytä verkkoa, vaan rakentavat `Player`-oliot
suoraan.
