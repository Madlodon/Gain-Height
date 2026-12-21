# Gain Height

Plateformer 3D de précision : grimper une tour géante faite d'objets de toutes sortes (conteneurs,
caisses, échafaudages, véhicules, rochers…), sur une île au milieu de l'océan.
Unreal Engine 5.8, 100 % Blueprint (aucun C++).

## Ce qu'il y a dans le jeu

### Contrôles
- `WASD` : marcher
- `Shift` + `WASD` : courir (sprint)
- `Espace` : sauter
- Souris : caméra
- `V` : basculer entre la vue troisième personne et première personne
- `E` : interagir (lire un panneau d'information)
- `R` (maintenir 1 seconde) : retourner au dernier checkpoint
- `Tab` : pause et options

### Déplacement et *game feel*
- **Marche par défaut, course avec sprint** : on marche normalement et on court en maintenant `Shift`.
- **Départs et arrêts nets** : le personnage accélère et freine presque instantanément, sans glisser
  quand on relâche les touches.
- **Saut vif** : une gravité plus forte et une impulsion plus grande gardent la même hauteur de saut,
  mais réduisent l'effet « flottant ».
- **Contrôle aérien** : on peut encore corriger sa trajectoire en plein saut.
- **Coyote time** : on peut encore sauter quelques fractions de seconde après avoir quitté le bord d'une plateforme.
- **Ledge forgiveness** : un petit coup de pouce vers le haut quand on arrive de justesse sur un rebord, ou un agrippement au rebord (*mantle*).
  Un saut clairement raté n'est pas rattrapé.
- **Caméra souple** : en troisième personne, la caméra suit le personnage avec un léger retard.
- **Particules à l'atterrissage** : un nuage de poussière apparaît quand on atterrit après une chute. Sa taille dépend de la vitesse de la chute.
- **Sons** : bruits de pas selon la surface (métal, caoutchouc…), sons de saut variés,
  son d'atterrissage dont le volume dépend de la hauteur de la chute.

### Animations
Personnage et animations Mixamo :
- immobile (idle) ;
- marche et course, avec une transition fluide selon la vitesse ;
- saut ;
- chute ;
- atterrissage normal, quand on saute sur une plateforme ;
- atterrissage dur, seulement après une vraie chute. Il s'interrompt dès qu'on se remet à bouger.

En vue première personne, le corps du personnage est caché pour ne pas gêner la caméra.

### Checkpoints et progression
- **Drapeaux** : toucher un drapeau sauvegarde la position.
- **Retour au checkpoint** : en maintenant `R`, ou en touchant un laser.
- **Mode « No Checkpoint »** : mode difficile sans checkpoints, activable dans le menu principal.
- **HUD** : hauteur actuelle et temps de jeu.
- **Sauvegarde** : dernier drapeau atteint, temps de jeu et options. Le menu principal permet de
  continuer ou de commencer une nouvelle partie.
- **Fin** : au sommet, on monte dans un avion qui décolle, puis le temps total s'affiche.

### Obstacles
Plateformes mobiles, ascenseur (avec sa musique), tapis roulants, trampolines, éboulement de
rochers qui repousse le joueur, salle de lasers fixes, mobiles et clignotants.

## Crédits

Le personnage et ses animations viennent de [Mixamo](https://www.mixamo.com) (Adobe). Ils sont
libres de droits pour un usage personnel, commercial ou non lucratif, mais ne peuvent pas être
redistribués ni revendus comme assets séparés. Voir la
[FAQ Mixamo](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html).

Certains assets (props, sons, matériaux) viennent de [Fab](https://www.fab.com).

D'autres modèles 3D (avion de fin, tapis roulant, torches) ont été créés dans Blender pour le
projet ; leurs fichiers sources sont dans `SourceArt/`.

Développé avec l'aide de [Claude](https://claude.com/claude-code) (Anthropic), qui a contribué à
construire les Blueprints, les niveaux et les outils du projet dans l'éditeur Unreal.
