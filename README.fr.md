# Boîte à toploaders nid d'abeille (100 cartes)

[![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/TRlbXsQ2yu)
[![PayPal](https://img.shields.io/badge/PayPal-003087?logo=paypal&logoColor=white)](https://paypal.me/alarcier)

[English](README.md) · **Français**

Une boîte empilable avec couvercle pour une centaine de toploaders de cartes à collectionner
(Pokémon, Magic…). Les toploaders tiennent debout : on les feuillette comme dans un trieur.
Les murs sont un nid d'abeille organique : la taille des alvéoles varie en douceur sur la boîte.

| Fermée | Bac |
|---|---|
| ![Boîte fermée](docs/closed.png) | ![Bac](docs/body.png) |
| **Couvercle soulevé** | **Empilées** |
| ![Couvercle soulevé](docs/lid_lifted.png) | ![Empilées](docs/stacked.png) |

## Caractéristiques

- Contient environ **100 toploaders standard 3" × 4"** (35 pt), debout, avec de la place pour feuilleter.
- Les murs du bac s'arrêtent à mi-hauteur des toploaders : les cartes se prennent facilement.
- Le couvercle glisse sur le bac et repose sur une collerette perforée ; des biseaux sur les deux bords le guident.
- Coins arrondis, dessus et dessous plats : les boîtes fermées s'empilent.
- Murs en nid d'abeille, côté plat en haut : les alvéoles s'impriment sans supports.

| Pièce | Dimensions |
|---|---|
| Bac | 199 × 85 × 56,8 mm |
| Couvercle | 199 × 85 × 60,7 mm |
| Fermée | 199 × 85 × 105,4 mm |

Les fichiers STL sont dans [`stl/`](stl), déjà orientés pour l'impression :
`toploader_box_100_body.stl` (bac) et `toploader_box_100_lid.stl` (couvercle, retourné).

## Impression

| Réglage | Valeur |
|---|---|
| Matière | PLA (le PETG marche aussi) |
| Hauteur de couche | 0,2 mm |
| Supports | aucun |
| Plateau | les deux pièces tiennent sur un plateau de 220 × 220 mm |
| Orientation | celle des STL : bac sur son fond, couvercle retourné |

![Orientation du couvercle](docs/lid_print_orientation.png)

Impression de référence : Ender-3 V3 KE, Cura 5.6, les deux pièces sur un plateau :
environ 12 h 30 et 29,5 m de filament (environ 90 g de PLA).

Le couvercle a 0,3 mm de jeu. Fais un petit essai d'abord si ton imprimante est serrée.

## Personnaliser (Fusion 360)

Le modèle est entièrement généré par un script Python Fusion 360.

1. Dans Fusion : **Utilitaires > Compléments > Scripts et compléments**, clique sur **+** à côté
   de *Mes scripts*, choisis le dossier [`fusion/generate_box`](fusion/generate_box), puis exécute `generate_box`.
2. Le script crée un nouveau design avec tous les paramètres
   (**Modifier > Modifier les paramètres**). Les principaux :

| Paramètre | Défaut | Rôle |
|---|---|---|
| `nb_tl` | 100 | nombre de toploaders |
| `tl_e` / `tl_w` / `tl_h` | 1,6 / 77 / 101 mm | épaisseur, largeur, hauteur d'un toploader (mesurer 10 empilés et diviser par 10) |
| `foison` | 1,2 | place en plus pour feuilleter |
| `h_ratio` | 0,55 | hauteur des murs du bac / hauteur d'un toploader |
| `ep_mur` / `ep_fond` / `ep_couv` | 1,6 / 1,2 / 1,2 mm | épaisseurs des murs, du fond et du couvercle |
| `jeu_couv` | 0,3 mm | jeu du couvercle |
| `hex_d` / `hex_gap` / `r_hex` | 6 / 1,5 / 0,8 mm | taille des alvéoles (entre plats), matière entre elles, arrondi |
| `hex_var` / `hex_bruit` / `graine` | 0,4 / 35 mm / 1 | variation de taille, échelle du bruit, graine aléatoire |
| `r_coin` / `biseau` | 6 / 0,8 mm | rayon des coins, biseau d'emboîtement |

Les alvéoles sont dessinées une par une (un motif Fusion ne peut pas varier en taille) : elles
ne suivent donc pas seules les changements de paramètres. Installe le complément
[`fusion/RegenAlveoles`](fusion/RegenAlveoles) (copie le dossier dans
`%APPDATA%\Autodesk\Autodesk Fusion 360\API\AddIns`, puis exécute-le depuis *Scripts et compléments*) :
il ajoute un bouton **Regenerer les alveoles** dans **Solide > Modifier**, qui redessine les alvéoles
avec les nouvelles valeurs en un seul recalcul. Compte quelques minutes pour un millier d'alvéoles.

## Licence

[CC BY-NC-SA 4.0](LICENSE) : tu peux partager et adapter le modèle pour un usage non commercial,
en citant l'auteur et sous la même licence.
