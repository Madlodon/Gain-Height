# Gain Height

Plateformer 3D de précision : grimper une tour géante faite d'objets hétéroclites.
Unreal Engine 5.8, 100 % Blueprint.

## Ce qu'il y a dans le jeu

### Contrôles
- `WASD` : marcher
- `Shift` + `WASD` : courir (sprint)
- `Espace` : sauter
- Souris : caméra

### Déplacement et *game feel*
- **Marche par défaut, course avec sprint** : on marche normalement et on court en maintenant `Shift`.
- **Coyote time** : on peut encore sauter quelques fractions de seconde après avoir quitté le bord d'une plateforme.
- **Ledge forgiveness** : un petit coup de pouce vers le haut quand on arrive de justesse sur un rebord, ou un agrippement au rebord (*mantle*).
- **Particules à l'atterrissage** : un nuage de poussière apparaît quand on atterrit après une chute. Sa taille dépend de la vitesse de la chute.

### Animations
Personnage et animations Mixamo :
- immobile (idle) ;
- marche et course, avec une transition fluide selon la vitesse ;
- saut ;
- chute ;
- atterrissage normal, quand on saute sur une plateforme ;
- atterrissage dur, seulement après une vraie chute. Il s'interrompt dès qu'on se remet à bouger.

## Crédits

Le personnage et ses animations viennent de [Mixamo](https://www.mixamo.com) (Adobe). Ils sont
libres de droits pour un usage personnel, commercial ou non lucratif, mais ne peuvent pas être
redistribués ni revendus comme assets séparés. Voir la
[FAQ Mixamo](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html).
