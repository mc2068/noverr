# NOVERR

Boutique de démonstration pour une marque imaginaire de bonnets d'altitude.

**[Voir le site](https://mc2068.github.io/noverr/)**

![Le site sur ordinateur](captures/ordinateur.jpg)

## Ce que fait le site

- Le grimpeur suit la souris du regard. Choisir un modèle fait entrer dans son œil, puis le bonnet apparaît en 3D devant la montagne.
- 4 modèles et 8 couleurs, avec les prix en dinars tunisiens.
- Un prénom de 10 caractères sur l'écusson, en lettres latines ou arabes.
- La neige se pose sur la laine et tombe quand on fait tourner le bonnet vite. Le vent agite les fibres.
- Un double-clic rapproche la caméra des mailles.
- Le sac reste dans le navigateur du visiteur. Aucune commande n'est envoyée et rien n'est payé.

![Le site sur téléphone](captures/telephone.jpg)

## Lancer le site chez soi

```
npm install
npm run build
npm start
```

Puis ouvrir http://localhost:4173/.

## Où se trouve quoi

| Dossier | Contenu |
|---|---|
| `docs/` | Le site prêt à servir. `docs/accueil/accueil.js` anime le grimpeur, l'œil et la montagne. |
| `src/` | Le bonnet 3D (`produit.js`) et le sac (`panier.js`), réunis dans `docs/produit.js` par `npm run build`. |
| `blender/` | Les scripts qui ont servi à modéliser les bonnets et à préparer la laine. |

Les modèles des bonnets sont faits par script dans Blender 5.3. L'affichage utilise WebGL 2 et [Three.js](https://threejs.org) (licence MIT). Le visage du grimpeur est une image générée par IA.
