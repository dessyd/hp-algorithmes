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

## 2. Git : remote, push, signatures

- **Remote SSH** : `git@github.com:...` marche si la clé SSH du `~/.ssh/config`
  est enregistrée sur le compte. En HTTPS, git bloque sans credentials
  (`could not read Username`) — préférer SSH, ou HTTPS avec token.
- **Push bloqué sur Touch ID** : le ControlMaster SSH expire (30 min) ; au-delà,
  l'auth Secure Enclave demande Touch ID et bloque en headless. Contournement :
  `git push https://x-access-token:$(gh auth token)@github.com/USER/REPO.git main`.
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

## 3. CI

- **Codeberg (Woodpecker)** : le CI n'est pas actif par défaut sur un dépôt privé :
  `PATCH /api/v1/repos/{owner}/{repo}` avec `{"has_actions": true}` (scope
  `write:repository` requis). Ensuite chaque push crée un run — mais les
  **runners partagés peuvent être indisponibles** (runs bloqués `waiting`,
  `runner_id: null`, même avec un workflow `alpine` minimal) : c'est de
  l'infra, pas du config.
- **GitHub Actions** : `actions/upload-artifact@v4` est déprécié (Node 20) →
  passer à `@v6` (Node 24) ; vérifier dans les logs du run (0 occurrence de
  « deprecated » après correction). Les artefacts se téléchargent par
  `gh run download <run_id> -R <repo>`.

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
  (release GitHub). Le TUI se pilote par pseudo-terminal : `R/S` = **F5**
  (`\x1b[15~`) et lance **le label `"A"` en dur** ; `Ctrl+C` (`\x03`) quitte
  proprement et sauvegarde le state.
- **Injection de programmes** : le state JSON (`--state-file`) contient
  `state.program` = liste d'ops (`{"Lbl":"A"}`, `"Mod"`, `{"StoReg":1}`,
  `{"Test":"XNeZero"}`, `{"PushNum":{"m":"12","e":0}}`…). Noms exacts des ops
  dans `hp41-core/src/ops/mod.rs` — piège : c'est **`Frc`**, pas `Frac`
  (une op inconnue fait rejeter tout le `program`).
- **Format `.raw`** (bare V41/Free42) : opcodes FOCAL standard — `LBL "A"` =
  `CF F1 41`, `LBL 00` = `0xD5`, `GTO 00` = `D0 00`, `END` = `C0 00 0D`,
  `STO nn` = `E0 nn`, `RCL nn` = `E1 nn`, `MOD` = `0x6C`, `INT` = `0x6D`,
  `X#0?` = `0x32`, `PRX` = `0x7E`, `ENTER` = `0x83`, `LASTX` = `0x76`,
  `X<>Y` = `0x71`, `÷` = `0x43`, `×` = `0x42`, `−` = `0x41`, `+` = `0x40`.
- **Sémantique MOD** : `MOD` calcule **Y mod X** (vérifié : 12 ENTER 8 MOD → 4).
- **LASTX après MOD** : sur vrai HP-41, LASTX = X avant MOD ; dans cet émulateur
  ce n'est pas garanti → préférer `ENTER` + `LASTX` + `X<>Y` ou les registres.
- **Optimisations HP-41 qui marchent** : labels numériques (opcodes courts),
  pile au lieu de registres quand possible (PGCD : 21 lignes/37 octets →
  11 lignes/16 octets stack-only), un seul `END` (sert de RTN), `MOD` à la
  place de `÷ INT × − X<>Y`.

## 7. Organisation de la session

- Toujours pousser et **vérifier le CI** après chaque commit significatif
  (`gh api repos/.../actions/runs?per_page=1`).
- Le PDF local est dans le dossier du projet (`main.pdf`, ignoré par git) ;
  la version CI est l'artefact `algorithmes-pdf` du dernier run.
