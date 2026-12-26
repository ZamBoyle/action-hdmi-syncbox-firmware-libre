**Français** · [English](README.en.md)

# Nos ajouts au firmware

**Tu n'en as pas besoin pour le guide.** Le firmware de vevsvevs suffit pour le ruban. Ces fichiers sont pour toi si tu veux que d'autres lampes suivent aussi l'image, ou si ta Shield donne des couleurs pâles au ruban.

| Fichier | Ce qu'il ajoute |
|---|---|
| `e131_out.h` | Le boîtier envoie aussi l'image, en 16 × 16 points, à un appareil de ton réseau |
| `rec2020.h` | Des couleurs justes sur le ruban quand le lecteur reste en 4K HDR tout le temps |
| `ajouter.sh` | Récupère le firmware de vevsvevs et y met ces ajouts |
| `reglages-en-plus.yaml` | Les lignes à recopier dans `hdmi_syncbox.yaml` |

Deux autres changements viennent avec : le ruban s'éteint quand il n'y a plus d'image, au lieu de montrer sa couleur fixe, et un réglage garde une petite lueur sur une image noire.

**La limite de `rec2020.h` :** il est fait pour un film ordinaire sur un lecteur qui reste en 4K HDR, comme une Shield. Avec un vrai film HDR10, les couleurs du ruban seront sans doute fausses, réglage activé ou non : le boîtier reçoit alors des valeurs codées en PQ (un blanc de 203 nits y vaut 148 sur 255), [comme matiserv l'a mesuré](https://github.com/matiserv/action-hdmi-sync-box/issues/1#issuecomment-8097040812). Il faudrait passer du PQ à la lumière, puis du BT.2020 au BT.709, comme le fait son firmware pour l'ESP32. Nous ne l'avons pas encore fait.

## S'en servir

Fais d'abord le [guide](../README.md) jusqu'au bout. Puis télécharge ce dépôt et lance le script :

```bash
cd ~/boitier-hdmi
git clone https://github.com/ZamBoyle/action-hdmi-syncbox-firmware-libre guide
cd guide/firmware
./ajouter.sh ~/boitier-hdmi/avec-ajouts
cp ~/boitier-hdmi/action-hdmi-syncbox/secrets.yaml ~/boitier-hdmi/avec-ajouts/
```

Dans `~/boitier-hdmi/avec-ajouts/hdmi_syncbox.yaml`, recopie les lignes de `reglages-en-plus.yaml`. Remets-y aussi ce que tu avais changé dans l'autre fichier : les blocs du ruban et `encryption: {}`. Puis fabrique et envoie, avec l'adresse de ton boîtier :

```bash
cd ~/boitier-hdmi
source outils/bin/activate
cd avec-ajouts
esphome compile hdmi_syncbox.yaml && esphome upload hdmi_syncbox.yaml --device 192.168.1.50
```

## Ce que le boîtier envoie

L'image part en **E1.31** (aussi appelé sACN), un format courant pour les lumières, sur le port UDP 5568 :

- 256 points, ligne par ligne, en rouge, vert, bleu ;
- 170 points dans le premier univers, 86 dans le suivant ;
- les couleurs brutes, sans correction ;
- 10 à 12 images par seconde environ, et seulement quand il y a un signal HDMI.

L'image part **sans être chiffrée** : toute personne sur ton réseau peut la voir, en 16 × 16 points. Tant que `e131_address` est vide, rien n'est envoyé.

Chez nous, une appli maison la reçoit. Nous ne l'avons pas essayé avec d'autres logiciels. Un logiciel strict peut la refuser : l'identifiant de l'expéditeur (le « CID ») est à zéro, et les deux univers partagent le même compteur.

## Licence

MIT, comme les firmwares dont ils partent. Le paquet E1.31 suit le modèle de celui de [matiserv](https://github.com/matiserv/action-hdmi-sync-box).
