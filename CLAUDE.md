# Gain Height — consignes pour Claude

Projet Unreal Engine 5.8, **100 % Blueprint** (pas de C++), basé sur le template Third Person.
Cours 420-5J3-SO (Développement d'un jeu vidéo), projet **solo** d'environ un mois. Le Game Design
Document a été remis le 28 octobre 2026. Dépôt GitHub : `Madlodon/Gain-Height`.
Toujours répondre en **français**.

## Façon de travailler
- Claude construit dans l'éditeur via `unreal-mcp` (plugins `ModelContextProtocol` + `AllToolsets`,
  serveur `http://127.0.0.1:8000/mcp`). **L'éditeur Unreal doit être ouvert.**
- Claude ne peut pas juger le jeu en jouant, surtout le *game feel*. À la fin d'une tâche, donner à
  Madlodon des étapes de test précises (quoi faire, quoi observer) et attendre sa validation.
- Committer seulement après la validation de Madlodon (voir « Git et GitHub » plus bas).
- Une fonctionnalité à la fois ; ne pas commencer la suivante sans le feu vert de Madlodon.
- Réutiliser ce que le moteur et le template fournissent déjà (`BP_ThirdPersonCharacter`,
  `CharacterMovementComponent`, `IA_Move`/`IA_Jump`/`IA_Look`, `IMC_Default`, meshes de
  `LevelPrototyping`) ; ne pas recréer ce qui existe.
- Importer des assets externes (packs, musiques, sons) demande l'**approbation de Madlodon**.

## Git et GitHub
- **Plusieurs petits commits**, jamais un seul gros commit : découper le travail d'une
  fonctionnalité en étapes logiques (ex. ajout d'un composant, puis de sa logique, puis du réglage
  des valeurs), chacune dans son propre commit.
- Messages **courts et concis**, en anglais, au format *Conventional Commits* :
  `<type>: <description>` (description à l'impératif, en minuscules, sans point final, ~50
  caractères max). Ajouter un corps seulement si le *pourquoi* n'est pas évident.
- Types : `feat:` (nouvelle fonctionnalité), `fix:` (correction), `refactor:` (réorganisation sans
  changer le comportement), `tweak:` (ajustement de valeurs / *game feel*), `chore:` (config,
  projet, dépendances), `docs:` (documentation, `CLAUDE.md`), `asset:` (ajout/import d'assets).
  Ex. : `feat: add coyote time to climber jump`, `tweak: raise JumpBufferTime to 0.15`.
- **Aucune attribution à Claude** : pas de ligne `Co-Authored-By: Claude…` dans les commits, pas
  de mention « Generated with Claude Code » dans les PR ou issues. Madlodon doit être le seul
  auteur visible sur GitHub.
- Committer seulement après la validation de Madlodon. Fermer Unreal ou sauvegarder tous les
  assets (`Save All`) avant de committer. Ne pas pousser sans que Madlodon le demande.
- `gh` n'est pas dans le PATH : utiliser `C:\Program Files\GitHub CLI\gh.exe`.

## Le jeu (résumé du GDD)
Plateformer 3D de précision / escalade, dans l'esprit de *Only Up!* : grimper une tour géante
faite d'objets hétéroclites (conteneurs, caisses, échafaudages, tuyaux, véhicules…). Une chute
peut faire perdre beaucoup de hauteur. Pas de combat, pas de monétisation, classement E.

- **Vue** : troisième personne par défaut, bascule première/troisième personne avec `V`.
- **Contrôles** : `WASD` bouger, `Espace` sauter, souris caméra, `V` changer de vue,
  `E` interagir, `Échap` pause/options.
- **Checkpoints (drapeaux)** placés à la main ; atteindre un drapeau sauvegarde la position.
- **Mode « No Checkpoint »** (hardcore) activable dans les options.
- **HUD** : hauteur actuelle et temps de jeu en haut à gauche, mode de vue, invite d'interaction.
- **Sauvegarde** : dernier drapeau atteint, temps de jeu (et cosmétiques s'il y en a).
- **Fin** : au sommet, afficher la fin et le temps total.

## Rétroaction de l'enseignant (prioritaire sur le GDD)
Note du GDD : 12/15. Christopher Massé demande de :
- **Recentrer le scope** sur le jeu principal : l'escalade/plateforme et le système de
  checkpoints. **Un seul mini-jeu au maximum, voire aucun** ; les cosmétiques passent après.
- **Préciser ce qui déclenche le retour au checkpoint** (chute sous le drapeau ? touche de
  « reload » ? les deux ?). → **À décider avec Madlodon** avant de coder ce système.
- **Mettre l'accent sur le *game feel*** plus que tout le reste, et pouvoir **démontrer et
  expliquer** chaque technique :
  - *Coyote time* : on peut encore sauter quelques fractions de seconde après avoir quitté le bord.
  - *Jump buffering* : un saut appuyé juste avant l'atterrissage est quand même exécuté.
  - *Ledge forgiveness* : aider le joueur qui arrive de justesse sur un rebord (correction de
    coin, petit coup de pouce vers le haut, ou agrippement au rebord / *mantle*).
  - Autres pistes : hauteur de saut variable (relâcher `Espace` plus tôt = saut plus court),
    contrôle aérien, retour caméra/son à l'atterrissage.
  Chaque technique doit avoir ses valeurs exposées (variables catégorisées, ex. `CoyoteTime`,
  `JumpBufferTime`) pour pouvoir les ajuster et les montrer. Garder une courte explication de
  chacune (dans les commentaires du graphe et dans les réponses à Madlodon).
- La remarque « En anglais ? » visait la langue du document remis ; les noms dans l'éditeur
  restent en anglais (voir plus bas).

### Ordre de priorité
1. Déplacement et saut avec un bon *game feel* (coyote time, buffering, ledge forgiveness…).
2. Caméra et bascule première/troisième personne.
3. Checkpoints (drapeaux), retour au checkpoint et mode « No Checkpoint ».
4. HUD hauteur + temps, sauvegarde.
5. Construction de la tour (sections, difficulté), intro/fin, sons et musique.
6. Seulement s'il reste du temps : un mini-jeu et des cosmétiques.

## Normes de nommage
Suivre le guide de style Unreal (préfixes d'assets) et nommer **tout** clairement : assets,
composants, variables et acteurs placés dans le niveau. Aucun nom par défaut
(`Cube`, `StaticMesh`, `NewVar_0`, `SM_Cube7`…).

**Tout ce qui est dans l'éditeur est en anglais** : noms d'assets, de composants, de variables,
de fonctions, catégories, labels d'acteurs, dossiers, commentaires de graphes et textes affichés
en jeu (widgets). Les **messages de commit sont aussi en anglais**. Seules les réponses à
Madlodon restent en français.

### Assets (Content Browser)
| Type | Préfixe | Exemple |
|---|---|---|
| Blueprint (acteur) | `BP_` | `BP_CheckpointFlag`, `BP_ClimberCharacter` |
| Game Mode / Player Controller | `BP_` | `BP_GainHeightGameMode` |
| Component Blueprint | `BPC_` | `BPC_JumpAssist` |
| Widget | `WBP_` | `WBP_HUD`, `WBP_PauseMenu`, `WBP_Settings` |
| Save Game | `BP_` + `SaveGame` | `BP_GainHeightSaveGame` |
| Enum / Struct | `E_` / `S_` | `E_ViewMode` |
| Interface Blueprint | `BPI_` | `BPI_Interactable` |
| Level | `Lvl_` | `Lvl_Tower` |
| Static Mesh / Material / Mat. Instance | `SM_` / `M_` / `MI_` | `MI_FlagCloth` |
| Anim Sequence / Blend Space / Anim BP | `A_` / `BS_` / `ABP_` | `A_Climber_Mantle` |
| Texture (suffixe `_D` diffuse, `_N` normal…) | `T_` | `T_Flag_D` |
| Sound Wave / Sound Cue | `S_` / `SC_` | `SC_Land`, `SC_CheckpointReached` |
| Input Action / Mapping Context | `IA_` / `IMC_` | `IA_SwitchView`, `IA_Interact` |
| Curve | `Curve_` | `Curve_LandingCameraShake` |

Les nouveaux assets du projet vont dans `Content/GainHeight/` (sous-dossiers `Blueprints/`,
`Characters/`, `UI/`, `Maps/`, `Materials/`, `Audio/`, `Input/`, `Data/`). Ne pas modifier les
assets du template en place : les dupliquer dans `Content/GainHeight/` au besoin.

### Composants d'un Blueprint
`<Type>_<Rôle>` en PascalCase : `Mesh_FlagPole`, `Mesh_FlagCloth`, `Box_CheckpointTrigger`,
`Arrow_RespawnPoint`, `Camera_FirstPerson`, `SpringArm_ThirdPerson`.

### Variables et fonctions
PascalCase ; booléens préfixés `b` (`bIsGrounded`, `bCheckpointsEnabled`). Fonctions = verbe
(`RespawnAtCheckpoint`, `ToggleViewMode`). Catégoriser les variables exposées dans l'éditeur
(`Game Feel`, `Camera`, `Checkpoint`…).

### Acteurs placés dans le niveau (World Outliner)
- Label explicite `<Rôle>_<Détail>_<NN>` : `Platform_Crate_01`, `Platform_Container_03`,
  `CheckpointFlag_01`, `PlayerStart_Main`, `KillZone_Bottom`.
- Ranger dans des dossiers : `Environment/Section01`, `Environment/Section02`…,
  `Gameplay/Checkpoints`, `Gameplay/KillZones`, `Lighting`, `Audio`.
