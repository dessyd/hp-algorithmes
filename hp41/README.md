# Programmes HP-41 du recueil

Traductions FOCAL (HP-41C/CV/CX) des algorithmes du recueil, testées dans
l'émulateur [talent-factory/hp41-calculator-emulator](https://github.com/talent-factory/hp41-calculator-emulator).

| Fichier | Programme | Source |
|---|---|---|
| `pgcd.focal` / `pgcd.raw` | PGCD (Euclide) | chapitre 01 |

## `pgcd` — PGCD

- **Entrée** : `R01 = a`, `R02 = b` (avec `b > 0`) ; lancer par `R/S` (le label
  d'entrée est `A`) ou `XEQ "A"`.
- **Sortie** : `D = PGCD(a,b)` dans X et R01, imprimé par `PRX`.
- **Fichiers** : `pgcd.focal` (listing lisible), `pgcd.raw` (binaire bare
  V41/Free42, 29 octets — importable par `hp41 --import-raw pgcd.raw`, Free42,
  V41 ou carte magnétique).
- **Version optimisée MOD** : la boucle utilise `MOD` (X ← Y mod X) au lieu
  de `÷ INT × X<>Y −` : 9 pas par itération au lieu de 15, 15 lignes au lieu
  de 21, 29 octets au lieu de 37.

### Tests effectués dans l'émulateur (talent-factory v4.3, CLI `hp41`)

| a | b | résultat | attendu |
|---|---|---|---|
| 12 | 8 | 4 | 4 |
| 48 | 18 | 6 | 6 |
| 17 | 5 | 1 | 1 |
| 270 | 192 | 6 | 6 |
| 1071 | 462 | 21 | 21 |
| 7 | 13 | 1 | 1 |
| 100 | 75 | 25 | 25 |

7/7 conformes (version MOD). Le programme a été injecté dans le state JSON de
l'émulateur (champ `state.program`, ops `Lbl`/`RclReg`/`Mod`/`StoReg`/
`XySwap`/`Test(XNeZero)`/`Gto`/`PRX`/`Rtn`) puis lancé par R/S (F5). Sémantique
vérifiée : `MOD` calcule Y mod X (12 ENTER 8 MOD → 4).
