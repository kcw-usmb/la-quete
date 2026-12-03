# La Quête — le livre

Manuel d'économie politique en accès ouvert de Kristian Colletis-Wahl (Université Savoie Mont Blanc).

Site : https://kcw-usmb.github.io/la-quete/

## Licence

Le texte est sous licence [Creative Commons BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.fr) : partage et adaptation autorisés, sans usage commercial, en citant l'auteur et sous la même licence. Les polices (Inter, Source Serif 4) sont sous licence SIL Open Font License (voir `assets/fonts/`).

## Fonctionnement

- Les chapitres s'écrivent dans Google Docs. Chaque chapitre relu est exporté en Markdown dans `_sources/NN.md`.
- `python3 outils/construire.py` convertit les chapitres listés dans `PUBLIES` en pages Quarto (`chapitres/<adresse>/index.qmd`), refuse tout chapitre qui contient encore une balise `[À VÉRIFIER]` ou `[À COMPLÉTER]`, et régénère `_quarto.yml` et le sommaire de l'accueil.
- À chaque envoi sur `main`, GitHub Actions construit le site, le PDF et l'EPUB, et les publie sur GitHub Pages.
- Les adresses des chapitres sont définitives : ne pas les renommer sans redirection.
