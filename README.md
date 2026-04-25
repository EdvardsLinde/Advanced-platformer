# Advanced Platformer

Divdimensiju platformas spēle, rakstīta Python ar Pygame bibliotēku.
Spēlētājs pārvar trīs līmeņus ar arvien grūtākiem šķēršļiem — ienaidniekiem un bezdibeņiem — un cenšas sasniegt katras karstes karogu.

---

## Prasības / Requirements

- Python 3.9+
- pygame 2.x

## Uzstādīšana / Installation

```bash
git clone https://github.com/edvardslinde/advanced-platformer.git
cd advanced-platformer
pip install -r requirements.txt
```

## Palaišana / Running

```bash
python main.py
```

---

## Vadība / Controls

| Taustiņš | Darbība |
|---|---|
| `←` / `A` | Kustēties pa kreisi |
| `→` / `D` | Kustēties pa labi |
| `↑` / `W` / `SPACE` | Lēkt |
| `ESC` | Pauzēt / Atsākt |
| `Q` (pauzē) | Atgriezties galvenajā izvēlnē |
| `ENTER` | Apstiprināt / Turpināt |

---

## Spēles funkcijas / Features

- **3 līmeņi** ar pakāpeniski pieaugošu grūtību
- **Gravitācija un fizika** — pilns lēciena un kritiena modelis
- **Ienaidnieki** patrulē uz platformām, tos var uzveikt lēkjot virsū
- **Monētas** savāc punktus; katrā līmenī ir redzams atlikušo skaits
- **Dzīvību sistēma** — 3 dzīvības; pēc katras trāpīšanas ir īslaicīga neuzvaramība
- **Kamera** seko spēlētājam horizontāli ar izlīdzinājumu
- **Stāvokļu mašīna** — galvenā izvēlne, spēle, pauze, līmenis pabeigts, game over, uzvara

---

## Arhitektūra / Architecture

```
main.py       – ieejas punkts; inicializē Pygame un palaiž spēli
settings.py   – visas konstantes (ekrāns, fizika, krāsas, spēlētāja parametri)
player.py     – Player klase (kustība, fizika, sadursme, zīmēšana)
entities.py   – Platform, Enemy, Coin, Goal klases
levels.py     – 3 līmeņu datu definīcijas
game.py       – Game klase: galvenā cilpa, stāvokļu mašīna, HUD
```

### Loģiskie lēmumu punkti (≥ 7)

| # | Apraksts | Fails |
|---|---|---|
| 1 | Horizontāla sienu sadursme — spēlētājs apstājas pie platformas malas | `player.py` |
| 2 | Vertikāla sadursme — pristāšana uz platformas / trāpīšana griestos | `player.py` |
| 3 | Lēciens atļauts tikai tad, ja `on_ground == True` | `player.py` |
| 4 | Bojājums tiek piemērots tikai tad, ja `inv_timer == 0` (neuzvaramības pārbaude) | `player.py` |
| 5 | Ienaidnieks maina virzienu, sasniedzot patruļas robežu | `entities.py` |
| 6 | Ienaidnieka stomping (lēkšana virsū) vs. sānu trāpīšana | `game.py` |
| 7 | Dzīvības ≤ 0 → pārslēgšanās uz `game_over` stāvokli | `game.py` |
| 8 | Karoga sasniegšana → nākamais līmenis vai uzvara | `game.py` |
| 9 | Krišana ārpus ekrāna apakšas → dzīvību zaudēšana | `game.py` |
| 10 | Monētas savākšana pēc pārklāšanās noteikšanas | `game.py` |

---

## Testēšana / Testing

Spēle ietver šādus ievades validācijas mehānismus:

- Spēlētājs nevar aiziet pa kreisi no pasaules sākuma (`rect.left < 0` pārbaude)
- Lēciens iespējams tikai stāvot uz platformas (`on_ground` pārbaude)
- Bojājums netiek piemērots atkārtoti bez aizsardzības perioda (`inv_timer` pārbaude)
- Kritiena ātrums ir ierobežots ar `MAX_FALL_SPD`, lai novērstu platformu izlaišanu lielos ātroumos

---

## Failu struktūra / File Structure

```
advanced-platformer/
├── main.py
├── settings.py
├── player.py
├── entities.py
├── levels.py
├── game.py
├── requirements.txt
├── README.md
└── SRS.md
```

---

*Projekts izstrādāts kā programmēšanas kursa noslēguma darbs.*
