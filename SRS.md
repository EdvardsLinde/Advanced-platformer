# Programmas specifikācija (SRS)
## Advanced Platformer

**Versija:** 1.0  
**Datums:** 2026-04-24  
**Autors:** Edvards Linde

---

## 1. Pārskats

### 1.1 Mērķis

Izveidot divdimensiju platformas videospēli Python programmēšanas valodā, izmantojot Pygame grafisko bibliotēku. Spēle demonstrē reālas fizikālās simulācijas, sadursmes noteikšanu, ienaidnieku mākslīgo intelektu un daudzlīmeņu spēles dizainu.

### 1.2 Mērķauditorija

- Programmēšanas studentiem kā mācību projekts
- Spēļu izstrādes interesenti, kuri vēlas iepazīties ar Pygame
- Vecums: 14–25 gadi; minimālas iepriekšējas zināšanas par spēlēm nepieciešamas

### 1.3 Darbības vide

| Komponente | Prasība |
|---|---|
| Operētājsistēma | Windows 10+, macOS 12+, Linux (Ubuntu 20.04+) |
| Python | 3.9 vai jaunāks |
| Bibliotēka | pygame ≥ 2.0.0 |
| Ekrāna izšķirtspēja | minimums 800 × 600 pikseļi |
| Ievade | Tastatūra |

---

## 2. Funkcionālās prasības

### FR-01 Spēlētāja kustība
Spēlētājs var pārvietoties pa kreisi un pa labi ar bulttaustiņiem vai WASD.  
Horizontālais ātrums ir nemainīgs; kustība apstājas, atlaižot taustiņu.

### FR-02 Lēciens
Spēlētājs var lēkt, nospiežot ↑ / W / SPACE.  
Lēciens ir atļauts tikai tad, ja spēlētājs atrodas uz platformas (`on_ground == True`).

### FR-03 Gravitācija un fizika
Spēlētājam tiek piemērots gravitācijas paātrinājums katru kadru.  
Krituma ātrums ir ierobežots ar `MAX_FALL_SPD`, lai novērstu platformu izlaišanu.

### FR-04 Platformu sadursme
Spēlētājs pristā uz horizontālām virsmām, atsienas no vertikālām sienām un griestiem.  
Sadursme tiek aprēķināta divās asīs secīgi (vispirms horizontāli, tad vertikāli).

### FR-05 Ienaidnieki
Ienaidnieki patrulē starp definētām robežām.  
Ienaidnieku var uzveikt, lēkjot tam virsū; sānu kontakts atņem spēlētājam dzīvību.

### FR-06 Monētas
Monētas ir izvietotas katram līmenim.  
Savākta monēta piešķir 10 punktus un tiek noņemta no ekrāna.

### FR-07 Dzīvību sistēma
Spēlētājam sākotnēji ir 3 dzīvības.  
Pēc trāpīšanas ir 90 kadru aizsardzības periods (spēlētājs mirgo).  
Nolietojas dzīvībām → pārslēdzas uz `game_over` stāvokli.

### FR-08 Mērķis (karogs)
Katrā līmenī atrodas karoga posts.  
Sasniedzot karogu, līmenis tiek pabeigts; pēc trešā līmeņa tiek rādīts uzvaras ekrāns.

### FR-09 Kamera
Horizontālā ritināšana seko spēlētājam ar izlīdzinājumu (lerp koeficients 0.12).  
Kamera nevar ritināt pa kreisi no pasaules sākuma.

### FR-10 Spēles stāvokļi
Programma ietver šādus stāvokļus: `menu`, `playing`, `paused`, `level_complete`, `game_over`, `win`.

---

## 3. Nefunkcionālās prasības

| ID | Prasība |
|---|---|
| NFR-01 | Spēle darbojas ar ≥ 60 kadriem sekundē standarta datorā |
| NFR-02 | Kods ievēro PEP 8 stilu un ir sadalīts moduļos |
| NFR-03 | Visas entītijas ir iekapsulētas savās klasēs |
| NFR-04 | Nav ārēju aktīvo failu (attēli, audio) – grafika zīmēta programmatiski |
| NFR-05 | Spēle reaģē uz ievadi ≤ 1 kadra laikā |

---

## 4. Sistēmas arhitektūra

```
┌──────────────┐
│   main.py    │  Ieejas punkts – inicializē pygame, izveido Game, palaiž cilpu
└──────┬───────┘
       │
┌──────▼───────┐       ┌─────────────┐
│   game.py    │──────▶│  player.py  │  Kustība, fizika, sadursme, zīmēšana
│  Game klase  │       └─────────────┘
│  (stāvokļi,  │       ┌─────────────┐
│   cilpa,     │──────▶│ entities.py │  Platform, Enemy, Coin, Goal
│   HUD)       │       └─────────────┘
└──────┬───────┘       ┌─────────────┐
       └──────────────▶│  levels.py  │  Trīs līmeņu datu definīcijas
                       └─────────────┘
              Visiem moduļiem ir kopīgs:
                       ┌─────────────┐
                       │ settings.py │  Konstantes (ekrāns, fizika, krāsas)
                       └─────────────┘
```

### 4.1 Datu plūsma (viena spēles kads)

```
Notikumi (pygame.event)
        │
        ▼
game._handle_events()   ← tastatūras notikumi (lēciens, pauze, apstiprināt)
        │
        ▼
game._update(keys)
  ├─ player.update(keys, platforms)
  │     ├─ handle_input()            ← kustības taustiņi
  │     ├─ _apply_gravity()          ← fizikas aprēķins
  │     └─ move_and_collide()        ← sadursme ar platformām
  ├─ enemy.update()                  ← patrulēšana, virziens
  ├─ coin.update()                   ← animācija
  ├─ goal.update()                   ← karoga animācija
  ├─ [sadursme ar ienaidniekiem]
  ├─ [sadursme ar monētām]
  └─ [mērķa pārbaude]
        │
        ▼
game._draw_world()      ← fons → platformas → monētas → karogs → ienaidnieki → spēlētājs → HUD
        │
        ▼
pygame.display.flip()
```

---

## 5. Loģiskie lēmumu punkti

| # | Lēmums | Kur |
|---|---|---|
| 1 | Horizontāla sienas sadursme (`vel_x > 0` → labā siena, `vel_x < 0` → kreisā siena) | `player.py:move_and_collide` |
| 2 | Vertikāla sadursme (`vel_y ≥ 0` → griesti, `vel_y < 0` → grīda) | `player.py:move_and_collide` |
| 3 | Lēciens atļauts tikai ja `on_ground == True` | `player.py:jump` |
| 4 | Bojājums piemērots tikai ja `inv_timer == 0` | `player.py:take_damage` |
| 5 | Ienaidnieks maina virzienu pie patrulēšanas robežas | `entities.py:Enemy.update` |
| 6 | Stomping noteikšana: `vel_y > 0` un `rect.bottom ≤ en.rect.centery + 12` | `game.py:_update` |
| 7 | `lives ≤ 0` → pārslēgt stāvokli uz `game_over` | `game.py:_update` |
| 8 | Karoga sasniegšana → `level_complete` vai `win` | `game.py:_update` |
| 9 | `rect.top > SCREEN_H + 60` → zaudēt dzīvību / respawn | `game.py:_update` |
| 10 | Monētas savākšana pēc `rect.colliderect` | `game.py:_update` |

---

## 6. Ievades validācija

- Spēlētāja pozīcija pārbaudīta: `rect.left < 0` → piespiest pie pasaules kreisās malas
- Lēciena ievade ir ignorēta, ja `on_ground == False`
- Trāpīšanas ievade ir ignorēta, ja `inv_timer > 0`
- Krituma ātrums ir ierobežots ar `MAX_FALL_SPD = 16` pikseļi/kadrs
- Notikumu cilpa apstrādā tikai `KEYDOWN` notikumus — nereaģē uz `KEYUP` vai citiem

---

*Dokuments atbilst IEEE 830 SRS vadlīniju struktūrai.*
