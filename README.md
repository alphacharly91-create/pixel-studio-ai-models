# PIXEL STUDIO AI — modèles

Ce dépôt héberge uniquement les fichiers de modèles IA téléchargés par l'application PIXEL STUDIO AI, et son catalogue signé.

- Les fichiers de modèles sont publiés comme pièces jointes des *releases*, jamais dans l'historique git.
- Chaque modèle garde sa propre licence, celle de ses auteurs. Elle est indiquée dans la release du modèle, avec la notice et l'attribution exigées.
- Un modèle n'est publié ici qu'après lecture de la licence de son code et de ses poids. Les modèles dont l'usage commercial n'est pas autorisé ne sont pas publiés.
- L'application vérifie la taille et l'empreinte SHA-256 de chaque fichier avant de l'installer.
- `catalog.json` est signé (`catalog.json.sig`, Ed25519) : l'application refuse un catalogue dont la signature est fausse.

Aucune photo n'est envoyée : les modèles s'exécutent sur l'ordinateur de l'utilisateur.
