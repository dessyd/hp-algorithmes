# Leçons apprises — session décembre 2026

Rétrospective du projet `hp-algorithmes` (recueil LaTeX « Guide pratique de
programmation » HP + programmes HP-41). Document de référence pour les
prochaines sessions.

---

## 1. Compilation LaTeX

- **Moteur** : XeLaTeX via `latexmk` (défini dans `.latexmkrc`, `$pdf_mode = 5`).
  Toujours compiler avec `latexmk main.tex` (ou `make pdf`), jamais `xelatex`
  seul — les références croisées et la TdM demandent plusieurs passes.
- **Packages manquants** : installer via `tlmgr` (ex. `enumitem`, `titlesec`).
- **`	g` n'existe pas** dans cette config → utiliser `\tan`. Erreur typique
  « Undefined control sequence \tg ».
- **Vérification** : `scripts/check.sh` (0 erreur + 0 référence indéfinie = OK) ;
  `pdfinfo main.pdf` pour pages/taille.

## 2. Git : remote 100 % HTTPS (GitHub seul), signatures

- **Plus de SSH** : le ControlMaster SSH expire (~30 min) et l'auth Secure
  Enclave demande alors Touch ID, bloquant en headless. Le projet est passé
  entièrement en **HTTPS** :
  - remote : `https://github.com/dessyd/hp-algorithmes.git` ;
  - credentials : `gh auth setup-git` → git appelle `gh auth git-credential`
    pour github.com (le token est lu depuis le stockage de gh, pas de prompt
    bloquant). Ne PAS remettre un helper osxkeychain pour github.com.
- **Quel token ?** Un seul token suffit pour **tous** les dépôts du compte :
  un *classic PAT* scope `repo` (Developer settings > PAT) est global.
  Un *fine-grained PAT* est par dépôt (ou groupe de dépôts) — plus
  cloisonné, à préférer si un token fuite. Ne jamais commiter de token ;
  révoquer tout token exposé. Secours headless :
  `git push https://x-access-token:$(gh auth token)@github.com/USER/REPO.git main`.
  **Piège** : un push qui modifie `.github/workflows/*.yml` exige le scope
  `workflow` en plus — sinon `refusing to allow an OAuth App to create or
  update workflow ... without workflow scope`. **Résolu** : le token gh est
  maintenant « omnivore » (`gh auth refresh -h github.com -s repo -s workflow
  -s gist -s user -s read:org -s admin:org -s notifications -s admin:public_key
  -s admin:ssh_signing_key -s admin:gpg_key -s read:gpg_key -s delete_repo
  -s read:packages -s write:packages -s delete:packages`) et
  `gh config set git_protocol https --host github.com` : **tout passe en
  HTTPS**, y compris les commits de workflow. Vérifier avec `gh auth status`
  (protocol https + scope `workflow` présent). Plus besoin du push SSH de
  secours.
- **Signature des commits** : `commit.gpgsign=true` + `gpg.format=ssh` +
  `user.signingkey`. Deux pièges :
  1. la clé publique de signature doit être **enregistrée sur la forge** ;
  2. l'**email du commit doit correspondre à un email du compte** sur la forge,
     sinon « Aucune clé n'a été trouvée pour cette signature » (vérifié via
     `GET /repos/.../git/commits/{sha}` → `commit.verification.verified`).
  - Re-signer tout l'historique : `git filter-branch -f --env-filter '...' --commit-filter 'git commit-tree -S "$@"' -- --all`
    (les `git rebase --exec` plantent sur les commits vides — utiliser `--allow-empty`).
- **Ne jamais push `--force` aveuglément** : préférer `--force-with-lease` (mais
  après un filter-branch, `origin/main` est réécrit aussi → `--force` nécessaire).
- Codeberg est **hors scope** : plus aucune référence dans le dépôt
  (`.woodpecker.yaml` supprimé, CI = GitHub Actions uniquement).

## 3. CI (GitHub Actions uniquement)

- `actions/upload-artifact@v4` est déprécié (Node 20) →
  passer à `@v6` (Node 24) ; vérifier dans les logs du run (0 occurrence de
  « deprecated » après correction). Les artefacts se téléchargent par
  `gh run download <run_id> -R <repo>`.
- Le workflow fait tourner `scripts/hp41_artifacts.py` (python3 standard)
  avant `latexmk` : génération des `.raw`, des codes-barres PNG et des
  annexes — la CI n'a donc besoin que de TeX Live + python3.

## 4. Transcription PDF → LaTeX (à grande échelle)

- `pdftotext -layout` extrait bien le texte, mais **déforme les formules**
  (racines, fractions, exposants perdus) → reconstituer les maths à la main.
- **Déléguer par lots à des sous-agents** (6 agents × 6-7 chapitres) fonctionne
  bien : donner à chacun le chemin du repo, les plages de lignes du texte extrait,
  le modèle de fichier et les règles strictes (ancres uniques préfixées,
  commandes du style personnalisé).
- Toujours **recompiler et relire** après génération : les agents font des
  erreurs (ici : `\tg` non défini, section `release:` invalide dans Woodpecker).

## 5. Revue de justesse mathématique

- Faire relire chaque algorithme par des réviseurs **avec simulations numériques**
  (BigInt, exemples concrets) — pas seulement à l'œil.
- 41 chapitres → **14 erreurs réelles** trouvées et corrigées (ordre des
  opérandes, registres échangés, double soustraction, facteurs manquants,
  indicateurs binaires, unités rad/deg, tests inversés…). Voir commit
  `b111fd7`.
- Sémantique des **tests HP-41** : `X=0?` **saute** le pas suivant quand X≠0
  (condition fausse). Pour « boucle tant que X≠0 » → `X#0?`, pas `X=0?`.

## 6. Programmation HP-41 (émulateur talent-factory v4.3)

- **Émulateur CLI** : télécharger `hp41-cli-v4.3-aarch64-apple-darwin.tar.gz`
  (release GitHub). Le TUI se pilote par pseudo-terminal ; `Ctrl+C`
  quitte proprement et sauvegarde le state. **Lancement d'un programme :
  `XEQ "<label>"`** — F5 (R/S) ne lance que le label `"A"` en dur ; la
  modale `N` (XEQ-by-name) ne résout que les noms natifs. Pour un label
  utilisateur dans le CLI : mode USER (`u`) + `key_assignments` dans le
  state JSON (ex. `{"a":"PGCD"}`) puis touche `a` → `run_program("PGCD")` ;
  testé : PGCD(12,8)=4, (48,18)=6, (1071,462)=21, Pâques 2024=31,
  décomp(84)→7.
- **Labels d'entrée** : chaque programme a un label alpha contextuel
  (`PGCD`, `DIX*DIX`, `FRC`/`FRC*`, `DECOMP`, … voir `hp41/README.md`),
  **≤ 7 caractères**, conforme à `^[A-Z][A-Z0-9*+-]{0,6}$`, et **jamais un
  nom de fonction HP-41** (pas `FRAC` → `FRC`, pas `MOD`…). Labels locaux
  numériques (`LBL 00`) pour les boucles internes.
- **Injection de programmes** : le state JSON (`--state-file`) contient
  `state.program` = liste d'ops (`{"Lbl":"PGCD"}`, `"Mod"`, `{"StoReg":1}`,
  `{"Test":"XNeZero"}`, `{"PushNum":{"m":"12","e":0}}`…). Noms exacts des ops
  dans `hp41-core/src/ops/mod.rs` — piège : c'est **`Frc`**, pas `Frac`
  (une op inconnue fait rejeter tout le `program`).
- **Format `.raw` et codes-barres (table matérielle HP-41, PAS celle de
  l'émulateur)** : générés par `scripts/hp41_artifacts.py` à partir des
  listings FOCAL. **Référence absolue** :
  `literature.hpcalc.org/community/hp41-synthetic-prog.pdf` (table 2-1) ;
  croisée avec `txt2raw.pl` (Free42) et FocalMaster. Points clés :
  `LBL 00-14` = `01-0F` (1 octet), `LBL 15-99` = `CF nn`, `LBL "str"` =
  `C0 00 F<1+len> 00 <cars>`, `GTO 00-14` = `B1+n 00`, `GTO 15-99` =
  `D0 00 nn`, `GTO "str"` = `1D F<len> <cars>`, `XEQ nn` = `E0 00 nn`,
  `XEQ "str"` = `1E F<len> <cars>`, `GTO IND nn` = `AE nn`,
  `RCL 00-15` = `20-2F`, `STO 00-15` = `30-3F`, `RCL/STO/ST±*/ISG/DSE nn`
  = `90/91/92/93/94/95/96/97 nn` (2 octets, `IND` = +`0x80`, `IND X` = `F3`),
  `END` = `C0 00 0D`, littéral numérique : chiffre `d` → `0x1d`, `.` → `1A`,
  `E` → `1B`, `-` → `1C`, terminateur `00` (ex. `12.5` = `11 12 1A 15 00`),
  chaîne `"str"` = `F<len> <cars>`. Fonctions : `MOD` = `4B`, `INT` = `68`,
  `FRC` = `69`, `X#0?` = `63`, `X=0?` = `67`, `PRX` = `7E` (41) — attention
  l'émulateur a ses propres opcodes internes (ex. `Sq` = `0x53`), ne pas
  s'y fier pour le matériel.
- **Code-barres (wand HP-41)** : lignes de 13 octets de données + en-tête
  3 octets `[checksum_cumul, 0x10|numéro_ligne%16, (n_start<<4)|n_end]`,
  checksum = somme end-around-carry (mod 255) **cumulée sur les lignes**
  (type + overflow + données) ; chaque octet = 8 barres MSB d'abord
  (étroite=0, large=1 = 2× étroite, gap = étroite), la ligne commence par
  `00` et finit par `10` ; END patché `C0 00 0D` → `C0 00 2F` dans le
  code-barres seulement. Algorithme = `prog41bar.c` de **LIFUTILS** —
  `scripts/hp41_artifacts.py` produit des lignes **identiques 41/41** à
  `prog41bar < x.raw`. Pipeline PostScript de référence (US Letter, pas A4) :
  `prog41bar < hp41/NN.raw | barps "Titre" > NN.ps` ; l'annexe 2 du PDF (A4)
  rend les mêmes lignes en PNG (`figures/barcodes/*.png`).
- **Sémantique MOD** : `MOD` calcule **Y mod X** (vérifié : 12 ENTER 8 MOD → 4).
- **LASTX après MOD** : sur vrai HP-41, LASTX = X avant MOD ; dans cet émulateur
  ce n'est pas garanti → préférer `ENTER` + `LASTX` + `X<>Y` ou les registres.
- **Optimisations HP-41 qui marchent** : labels numériques (opcodes courts),
  pile au lieu de registres quand possible (PGCD : 21 lignes/37 octets →
  11 lignes/16 octets stack-only), un seul `END` (sert de RTN), `MOD` à la
  place de `÷ INT × − X<>Y`.
- **Anti-pattern à éviter : `GTO xx` immédiatement suivi de `LBL xx`** — le
  saut est un no-op (la chute naturelle atteint déjà le label). Pattern
  incorrect : `ISG 90 / GTO 00 / GTO 01 / LBL 01` → correct : `ISG 90 / GTO 00 /
  LBL 01` (quand ISG saute, on tombe sur LBL 01 par chute). Corrigé dans
  04, 05, 13, 14, 15, 18, 38.
- **`X>=Y?` et `X>=0?` N'EXISTENT PAS sur HP-41** (découvert par validation
  croisée lifutils, corr. ch24/ch36) : les octets `A0`-`A7` sont des préfixes
  **XROM** (fonctions périphériques, plage `A0 00`-`A7 FF`, cf.
  hp41-synthetic-prog.pdf) — encoder `X>=Y?` en `A2 60` produit `XROM 09,32`
  → `NONEXISTENT` sur machine nue. Équivalents natifs : double test
  `X>Y?` + `X=Y?` (mêmes GTO dupliqués, pile inchangée), `X<=0?` (1 octet),
  ou `X<=Y?` avec opérandes inversés. L'émulateur talent-factory implémente
  `X>=Y?` en « XEQ-by-Name only » (sans encodage octet) : les tests au niveau
  mnémonique ne détectent PAS ce genre d'erreur — seuls les tests au niveau
  octets (decomp41) la révèlent.
- **Les 3 sortes de labels HP-41** (taxonomie owner's manual + table des
  postfixes, vérifiée contre comp41 LIFUTILS octet par octet) :
  1. **numériques 00-99** — locaux au programme ; `LBL 00-14` = `01-0F`,
     `LBL 15-99` = `CF nn`, `GTO 00-14` = `B1+n 00`, `GTO 15-99` = `D0 00 nn`,
     `XEQ nn` = `E0 00 nn` ;
  2. **alpha locaux A-J et a-e** (postfixes `0x66-0x6F` et `0x7B-0x7F`) —
     locaux au programme, utilisables en mode USER (touches A-E) ; encodage
     `LBL = CF p`, `GTO = D0 00 p`, `XEQ = E0 00 p`. Dans nos `.focal` :
     **sans guillemets** (`LBL E`), comme le dialecte comp41 ; ch35 utilise
     `LBL E` / `XEQ E` pour son sous-programme ;
  3. **alpha globaux "..."** — recherche dans toute la mémoire (franchit
     les `END`) ; `LBL = C0 00 F<1+n> 00 <cars>`, `GTO = 1D F<n> <cars>`,
     `XEQ = 1E F<n> <cars>`. Dans nos `.focal` : **avec guillemets**.
  Seul `END` délimite un programme ; un programme peut comporter plusieurs
  labels globaux. Règle de conversion appliquée (session labels) : le label
  **initial** de chaque programme reste global (éventuellement suivi d'un
  label local pour la boucle, ex. `LBL "PGCD"` / `LBL 00`) ; les autres
  labels alpha d'un caractère passent en **alpha local** (sans guillemets).
  Convertis : 08 (`B`, entrée clavier itération), 15 (`B`, touche B),
  17 (`XEQ F`/`XEQ G` — F/G doivent être cléés dans le MÊME fichier
  programme, la recherche locale ne franchit pas les `END`), 28 (`B`,
  2e organigramme), 38 (`B`–`F`, les 5 entrées clavier du prisme).
  **22 inchangé** : `LBL "B"` y est le label initial du 2e programme
  (règle « l'initial reste global »). Validations : encodeur ≡ comp41,
  decomp41 41/41, codes-barres ≡ prog41bar, interpréteur old/new bit à bit
  + contrôles absolus (08 Horner → 2,0,2,5 documenté ; 28 Euler →
  γ = 0.577215661 et S₁₀₀ = 5.1873775 documenté).
- **Bug ch17 CORRIGÉ** (trouvé par l'interpréteur) : l ancienne ligne 09
  `X<>Y` inversait le ratio de Newton — le programme calculait `x - f'/f`
  au lieu de `x - f/f'` (trace pas à pas : `Div` = `Y/X` donne `f'/f` ;
  x₁ = 3 au lieu de 1.5 pour f=x²-2, x₀=1 ; divergence/oscillation).
  Correctif appliqué : suppression de cette ligne, renumérotation
  10-17 → 09-16. Validation : convergence vers √2 = 1.41421356237
  (écart 2e-16) en 4-6 itérations depuis x₀ = 1, 2 et 10, alors que
  l'ancienne version divergeait. Leçon pile : après `XEQ G` la pile est
  (X=f', Y=f) — un `X<>Y` avant `/` inverse le ratio car `/` = Y/X.
- **`END` en milieu de listing = frontière de programme sur le matériel** :
  un `XEQ`/`GTO` **local** (label numérique) ne franchit pas cette frontière
  (corr. ch35 : `END` → `RTN` pour garder main + sous-programme dans un seul
  programme). `END` ne doit apparaître qu'en toute fin ; au milieu, utiliser
  `RTN`. Cas légitime : plusieurs programmes dans un même `.raw` si chacun
  commence par un label **global** alpha (ch22 : `LBL "TRI"` … `END` …
  `LBL "B"`), appelés par l'utilisateur via `XEQ "nom"`.
- **lifutils comme oracle de validation indépendant** : `decomp41 -u -l` sur
  chaque `.raw` publié, comparé instruction par instruction aux sources FOCAL
  (script `/tmp/hp41test/compare_corpus.py`) — 41/41 conformes après
  corrections. Les « mnemonics incompatibles » de `comp41` n'étaient que des
  **graphies** : `FRAC`=`FRC`, `×`=`*`, `÷`=`/`, `X²`=`X^2`, `CLREG`=`CLRG`,
  `->P`=`R-P`, `->R`=`P-R`, `1 EEX 4`=`1E4` — `comp41` produit des octets
  identiques et les codes-barres sont identiques à `prog41bar`.
- **Méthode de validation avant/après une réécriture** : interpréteur HP-41
  Python fidèle (lift de pile désactivé par `ENTER`/`CLX`, tests qui sautent
  si FAUX, `GTO` local = occurrence suivante avec wrap) — comparer traces
  d'affichage + registres + pile sur les mêmes vecteurs d'entrée
  (`/tmp/hp41test/hp41interp.py`, validé sur PGCD 5/5 et sur l'exemple
  documenté de ch24). Compléter par des contrôles absolus (temps de lever/
  coucher du soleil ch35 vérifiés astronomiquement).
- **Vigilance pile dans les transcriptions** (bug ch36 corrigé) : après
  `ENTER` + nombre + `/`, la pile **descend** — un `X<>Y` qui suit ne
  retrouve pas la valeur d'avant (ch36 lignes 57-59 lisaient une valeur
  périmée pour calculer `b = (j+4712) mod 76`). Ne jamais supposer qu'une
  valeur survit dans Y à travers une opération binaire ; recalculer
  (`RCL 02 / 4712 / + / 76 / MOD`) ou utiliser les registres. Après
  correction, les dates de pleine lune de janvier tombent à ±1 jour sur
  4 années testées (2024-2027) — la précision « à un jour près » annoncée
  par le livre. Limite structurelle de l'algorithme publié (documentée
  dans algorithmes/36-pleine-lune.tex) : le jour ne dépend pas de m pour
  m ≥ 3.

## 7. Organisation de la session

- Toujours pousser et **vérifier le CI** après chaque commit significatif
  (`gh api repos/.../actions/runs?per_page=1`).
- Le PDF local est dans le dossier du projet (`main.pdf`, ignoré par git) ;
  la version CI est l'artefact `algorithmes-pdf` du dernier run.
