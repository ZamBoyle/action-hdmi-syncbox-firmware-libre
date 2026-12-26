# Libérer le boîtier HDMI d'Action, sans l'ouvrir

![Une télé dont la lumière déborde sur le mur, avec le boîtier HDMI posé dessous](images/accueil.png)

Le boîtier « HDMI Sync Box » d'Action allume un ruban derrière ta télé, aux couleurs de l'image. D'origine, il dépend d'une appli et d'un compte en ligne.

Ce guide remplace son programme interne (son **firmware**) par un programme libre. **Pas de vis, pas de soudure : tout passe par le Wi-Fi.** Ensuite, le boîtier se règle depuis une simple page web, chez toi.

**C'est pour toi si** tu sais copier une commande dans un terminal et choisir un réseau Wi-Fi sur ton téléphone. Chaque étape te dit ce que tu dois voir, et quoi faire si tu vois autre chose.

---

## Avant de commencer

### Est-ce le bon boîtier ?

Regarde le numéro d'article sur l'emballage ou l'étiquette :

| Numéro d'article | Ce guide |
|---|---|
| **3225765** (Action, LSC) ou **6208000100** (Eurodomest) | ✅ Oui, c'est la 2ᵉ génération |
| 3017060 | ❌ Non, c'est la 1ʳᵉ génération, avec une autre puce |

### Ce que tu gagnes, ce que tu perds

| Tu gagnes | Tu perds |
|---|---|
| Une page de réglages chez toi, sans compte ni cloud | L'appli d'origine : elle ne marchera plus |
| Bien plus de réglages de couleur et de lumière | Le retour au programme d'origine : on ne peut pas le sauvegarder sans ouvrir |
| Home Assistant, HyperHDR et Hyperion, si tu les utilises | Sans doute la garantie |

Si le boîtier te plaît tel quel, tu peux t'arrêter là. Il n'y a rien d'urgent à changer.

### Ce qu'il te faut

- **Le boîtier, jamais relié à l'appli d'origine.** L'appli peut proposer une mise à jour qui ferme la porte utilisée ici. S'il y est déjà, tu peux essayer quand même : si ça ne passe pas, il reste comme avant.
- **Un ordinateur sous Linux avec le Wi-Fi**, et [Docker](https://docs.docker.com/engine/install/). Le plus confortable : l'ordinateur sur câble réseau, et une clé Wi-Fi USB rien que pour le boîtier.
- **Un téléphone.**
- **Un réseau Wi-Fi en 2,4 GHz.** Le boîtier ne voit pas le 5 GHz. Presque toutes les box font les deux.

<details>
<summary>Je n'ai pas Linux</summary>

- **Avec Home Assistant :** l'[appli UnTuyaOS3 de seb5594](https://github.com/seb5594/Home-Assistant-UnTuyaOS3-App) fait l'étape 2. Il lui faut une clé Wi-Fi USB libre.
- **Avec un Raspberry Pi :** l'outil de l'étape 2 est testé par ses auteurs sur Raspberry Pi OS.

Nous n'avons essayé ni l'un ni l'autre.
</details>

### Le chemin

![Cinq étapes : préparer, ouvrir la porte, donner le Wi-Fi, envoyer, régler. Rien n'est modifié avant l'étape 2.](images/chemin.png)

L'étape 1 est la plus longue, et **elle ne touche pas au boîtier**. Fais-la la veille si tu veux : le jour même, il ne restera que le plus amusant.

---

## Étape 1 : préparer

### 1.1 Essaie le boîtier tel quel

![La source HDMI va dans le boîtier, le boîtier va dans la télé, le ruban et l'alimentation 12 V vont dans le boîtier](images/branchement.png)

Branche-le entre ton lecteur et ta télé, et regarde un film quelques minutes. Image, son, télécommande : tout doit aller. **S'il a un défaut, rapporte-le maintenant**, pendant que c'est encore possible.

N'ouvre pas l'appli d'origine : le ruban qui clignote en rouge est normal, le boîtier attend d'être associé.

> [!WARNING]
> Le boîtier et son ruban fonctionnent en **12 V**. La prise du ruban ressemble à de l'USB : n'y branche jamais un appareil USB, il grillerait.

### 1.2 Installe ESPHome

ESPHome fabrique le nouveau firmware. Dans un terminal, sous Ubuntu ou Debian :

```bash
sudo apt install git iw python3-venv
mkdir -p ~/boitier-hdmi && cd ~/boitier-hdmi
python3 -m venv outils
source outils/bin/activate
pip install esphome
esphome version
```

**Tu dois voir** un numéro de version, `2026.11.0` ou plus. Python 3.12 ou plus récent est nécessaire.

### 1.3 Récupère le firmware libre

Il est écrit par **vevsvevs**, d'après le travail de **matiserv** :

```bash
git clone https://github.com/vevsvevs/action-hdmi-syncbox
cd action-hdmi-syncbox
cp secrets.yaml.example secrets.yaml
openssl rand -base64 32
```

La dernière commande affiche une longue clé au hasard. Ouvre `secrets.yaml` dans un éditeur de texte et remplis les quatre lignes :

```yaml
wifi_ssid: "Ma maison"                      # le nom exact de ton Wi-Fi 2,4 GHz
wifi_password: "mon mot de passe Wi-Fi"
syncbox_api_key: "la longue clé affichée"
syncbox_fallback_password: "un mot de passe à inventer, 8 caractères au moins"
```

> [!IMPORTANT]
> Relis le nom et le mot de passe du Wi-Fi, majuscules et espaces compris. C'est l'erreur la plus facile à faire. Garde ce fichier pour toi, comme le firmware fabriqué : ils contiennent ton mot de passe.

### 1.4 Fabrique le firmware

```bash
esphome compile hdmi_syncbox.yaml
```

La première fois, l'outil télécharge beaucoup de choses : laisse-le travailler.

**Tu dois voir** à la fin `Successfully compiled program.`

**Tant que tu ne vois pas cette phrase, ne passe pas à l'étape 2.** Le plus souvent, c'est une faute de frappe dans `secrets.yaml`.

### 1.5 Prépare l'outil qui ouvre la porte

Il s'appelle **UnTuyaOS3** :

```bash
cd ~/boitier-hdmi
git clone https://github.com/tuya-cloudcutter/UnTuyaOS3
cd UnTuyaOS3
sudo docker compose build
```

Puis cherche le nom de ta clé Wi-Fi :

```bash
iw dev | grep Interface
```

**Tu dois voir** une ligne comme `Interface wlan1` ou `Interface wlx00c0ca123456`. Note ce nom.

✅ **Tout est prêt, et le boîtier est toujours comme neuf.**

---

## Étape 2 : ouvrir la porte

Le ruban te parle. Voici ce qu'il dit :

![Clignote vite : pas encore prêt. Clignote lentement : prêt. Rouge fixe : normal après l'étape 2. Suit l'image : gagné.](images/ruban-dit.png)

1. Pose le boîtier près de l'ordinateur et branche son alimentation, avec le ruban.
2. Attends qu'il **clignote lentement**. S'il clignote vite ou reste allumé, coupe et rallume son alimentation 3 fois de suite. Il en faut parfois 3 de plus.
3. Lance la commande, en remplaçant `wlan1` par le nom noté plus haut :

```bash
nmcli radio wifi on
sudo docker/run-isolated.sh wlan1 -p T1 -f custom-firmware/T1/esphome-kickstart-bk7238-tuya-2026-10-01.ota.ug.bin
```

<sub>La date dans le nom du fichier peut changer : `ls custom-firmware/T1` donne le bon. Si `nmcli` n'existe pas chez toi, passe cette ligne.</sub>

<details>
<summary>Ma clé Wi-Fi est refusée</summary>

Si la commande dit que le pilote ne peut pas aller dans un conteneur (`can't be moved into a container`), utilise l'autre mode de l'outil, qui pose les questions une à une :

```bash
sudo docker compose run --rm untuyaos3 -i wlan1
```

Choisis la puce **T1**, puis le fichier `esphome-kickstart-bk7238-tuya`. Ce mode est celui de la notice d'UnTuyaOS3. Nous ne l'avons pas essayé.
</details>

> [!CAUTION]
> **C'est ici que tu passes le point de non-retour**, dès que la ligne `Uploading` apparaît. À partir de là, ne débranche rien et laisse finir. Avant cette ligne, tu peux encore tout arrêter.

**Tu dois voir**, en deux minutes environ :

```text
Found open network: SmartLife-XXXX
Connected to SmartLife-XXXX
Uploading [########################################] 100.0%
OTA upload completed, but we didn't get a final confirmation packet.
```

**La dernière phrase fait peur, mais elle est normale.** Le boîtier a redémarré avant de dire merci. Nous avons eu la même, et tout allait bien.

Regarde maintenant :
- le ruban est **rouge et ne clignote plus** ;
- un nouveau réseau Wi-Fi est apparu : **`kickstart-bk7238-tuya`**.

Si tu vois ce réseau, le plus dur est fait. 🎉

---

## Étape 3 : donner le Wi-Fi

![Sur le téléphone, choisis le réseau kickstart-bk7238-tuya, puis donne le nom et le mot de passe de ton Wi-Fi](images/telephone.png)

1. Sur ton téléphone, choisis le réseau **`kickstart-bk7238-tuya`**. Il n'a pas de mot de passe.
2. Si le téléphone dit qu'il n'y a pas d'Internet, reste connecté quand même.
3. Une page s'ouvre. Sinon, va toi-même sur `http://192.168.4.1`.
4. Choisis ton Wi-Fi 2,4 GHz, entre le mot de passe et enregistre.

**Tu dois voir** le réseau `kickstart-bk7238-tuya` disparaître : le boîtier est parti sur ton Wi-Fi. Remets ton téléphone sur le tien.

<sub>Les images sont des dessins : les écrans changent un peu d'un téléphone à l'autre.</sub>

---

## Étape 4 : envoyer le firmware définitif

Cherche l'adresse du boîtier dans la page de ta box Internet, à la liste des appareils connectés. Elle ressemble à `192.168.1.50`. Puis, sur l'ordinateur :

```bash
cd ~/boitier-hdmi
source outils/bin/activate
cd action-hdmi-syncbox
esphome upload hdmi_syncbox.yaml --device 192.168.1.50
```

**Tu dois voir** `OTA successful`, puis `Successfully uploaded program.` Chez nous, l'envoi a pris 10 secondes. Un avertissement sur le chiffrement peut s'afficher : pour ce premier envoi, il est sans conséquence.

> [!IMPORTANT]
> **Laisse le boîtier branché et attends 5 minutes.** Il redémarre, et sa page peut rester muette tout ce temps. Chez nous, il lui a fallu 4 minutes. Ne coupe pas le courant pendant ce moment.

Ouvre ensuite `http://hdmi-syncbox.local`, ou l'adresse du boîtier, dans ton navigateur.

✨ **Si la page « HDMI Sync Box » s'affiche, ton boîtier est libre.**

---

## Étape 5 : régler la lumière

Remets le boîtier entre ton lecteur et ta télé, lance un film, et ouvre sa page.

<img src="images/reglages.png" width="520" alt="La page de réglages du boîtier, avec quatre réglages entourés en orange">

Commence par les réglages entourés en orange :

| Réglage | Ce qu'il fait | Le nôtre |
|---|---|---|
| **TV Backlight** | Allume le ruban. Choisis **Ambilight** dans la liste | Activé, 255 |
| **Ambilight brightness** | La force de la lumière pendant un film | 100 % |
| **HDMI: dim on dark center** | Baisse les bords quand le centre de l'image est sombre. À 0, les scènes sombres restent plus lumineuses | 0 % |
| **Color: level white** | Plus il est bas, plus la lumière est forte. Trop bas, les couleurs virent au blanc | 180 |

Change **un seul réglage à la fois**, et juge-le sur plusieurs films, le soir. Les goûts, les murs et les télés sont différents.

Deux conseils :
- **Ferme la page quand tu as fini.** Chez nous, le boîtier a mis plusieurs secondes à répondre à deux moments, et tout est revenu quand nous avons fermé une page restée ouverte sur un téléphone. Nous n'avons pas pu prouver le lien.
- **La page n'a pas de mot de passe.** Toute personne sur ton Wi-Fi peut l'ouvrir. N'ouvre jamais le boîtier vers Internet.

---

## Bien poser le ruban

### Où mettre les supports

Le ruban du kit mesure 258 cm. Voici comment nous l'avons posé sur une télé 55 pouces de 122 × 70 cm :

![Dix supports : cinq en haut, à 10, 35, 61, 87 et 112 cm du bord, et les autres sur les côtés, à 12, 36 et 60 cm du haut](images/supports.png)

- Commence par le support du milieu, en haut, puis va vers les coins.
- Arrondis le ruban dans les coins, ne le plie jamais.
- Télé éteinte, nettoie les endroits à coller avec un chiffon à peine humide d'alcool isopropylique, et laisse sécher. Chez nous, les adhésifs fournis se sont décollés : un bon double-face évite de recommencer.

### Combien de blocs sur chaque côté

Le ruban est fait de 28 blocs. Le firmware doit savoir combien tu en as à gauche, en haut et à droite. Il suppose **7, 14 et 7**. Sur notre 55 pouces, c'était **8, 12 et 8** :

![28 blocs de 3 LED : 8 à gauche, 12 en haut, 8 à droite. Le ruban commence en bas à gauche, vu de face.](images/blocs.png)

Pour changer, modifie ces lignes au début de `hdmi_syncbox.yaml`. **Le total doit faire 28.**

```yaml
  strip_leds_left: "8"
  strip_leds_top: "12"
  strip_leds_right: "8"
```

Puis fabrique et envoie, comme aux étapes 1.4 et 4 :

```bash
esphome compile hdmi_syncbox.yaml
esphome upload hdmi_syncbox.yaml --device 192.168.1.50
```

### Vérifier avec la mire

Affiche [cette image](outils/mire-coins.png) en plein écran sur la télé, par le lecteur branché au boîtier. Éteins la lumière et compte les LED allumées sur un côté :

![Avec 6 LED allumées de chaque côté, c'est bien réglé. Avec 9, ajoute un bloc de chaque côté.](images/verifier.png)

Si tu en comptes 9, ajoute 1 bloc à gauche et 1 à droite, et enlèves-en 2 en haut : le total reste à 28. Ces nombres viennent de notre 55 pouces, avec 8 blocs par côté : sur une télé bien plus grande ou plus petite, ils peuvent changer un peu.

---

## Si ça coince

Respire : la plupart des soucis se règlent en recommençant une étape.

![Trois cas : l'étape 2 ne part pas, rien n'a changé. Le Wi-Fi est mauvais, le boîtier ouvre son réseau de secours. Plus aucune réponse, il reste le câble série.](images/secours.png)

| Tu vois | Essaie |
|---|---|
| L'étape 2 ne trouve pas de réseau `SmartLife-XXXX` | Le boîtier clignote-t-il **lentement** ? Rapproche-le, et vérifie le nom de ta clé Wi-Fi |
| L'étape 2 s'arrête avant `Uploading` | Rien n'a été écrit. Remets le boîtier en clignotement lent et relance. Si ça échoue toujours, son firmware d'usine est peut-être trop récent |
| L'étape 2 se coupe pendant `Uploading` | Cherche d'abord le réseau `kickstart-bk7238-tuya`. S'il est là, continue à l'étape 3. Sinon, regarde si le boîtier clignote encore et relance |
| La clé Wi-Fi a disparu de l'ordinateur | Débranche-la et rebranche-la. La nôtre est revenue seule après quelques minutes |
| Le réseau `kickstart-bk7238-tuya` revient après l'étape 3 | Le mot de passe est faux, ou c'est un réseau 5 GHz. Recommence l'étape 3 |
| Plus rien après l'étape 4 | Attends 5 minutes, puis cherche le réseau `hdmi-syncbox-fallback`. Son mot de passe est celui que tu as inventé à l'étape 1.3. Il te laisse corriger le Wi-Fi |
| La page marche, mais le ruban reste éteint | Vérifie que **TV Backlight** est allumé et que la liste affiche **Ambilight** |
| Le ruban reste blanc quand la télé est éteinte | C'est le comportement prévu : sans image, il montre sa couleur fixe. Un appui court sur le bouton du boîtier l'éteint, un autre le rallume |
| Tout est déréglé | Bouton du boîtier tenu 10 secondes : il oublie tous les réglages, **Wi-Fi compris** |

**Et si plus rien ne répond ?** Il reste la réparation par câble série, boîtier ouvert. Nous ne l'avons jamais faite. Elle est expliquée chez [matiserv](https://github.com/matiserv/action-hdmi-sync-box).

---

## Pourquoi pas de firmware tout prêt ?

Parce que le firmware fabriqué contient **ton mot de passe Wi-Fi**, lisible par qui a le fichier. Ne partage jamais le tien. Et parce qu'il renferme du code du fabricant de la puce, sans licence claire pour le redistribuer. Tu fabriques donc le tien, à l'étape 1.4 : c'est une seule commande.

---

## Ce que nous avons vraiment testé

Ce guide raconte une vraie installation, faite le 25 décembre 2026 sur **un seul boîtier** :

| | |
|---|---|
| ✅ Fait et vérifié | Les étapes 2 à 5, deux mises à jour ensuite, la pose et la mire sur une 55 pouces, un film sur Netflix |
| 🔧 Différence avec toi | Notre boîtier tourne avec le firmware de vevsvevs et [nos ajouts](firmware/), pour envoyer aussi l'image à d'autres lampes. Le sien, sans nos ajouts, est celui de ce guide : nous l'avons fabriqué sans erreur, mais pas envoyé sur un boîtier |
| ❔ Jamais essayé | Le réseau de secours, la réparation par câble, un boîtier déjà passé par l'appli d'origine |

Tu fais cette modification à tes risques. Si tu y arrives, ou si tu bloques, ouvre une « issue » : ton essai aidera la personne suivante.

## Merci

Rien de tout ceci n'existerait sans eux :

- **[vevsvevs](https://github.com/vevsvevs/action-hdmi-syncbox)**, pour le firmware qui marche sans ouvrir le boîtier ;
- **[matiserv](https://github.com/matiserv/action-hdmi-sync-box)**, pour l'étude du boîtier et le premier firmware ;
- **[UnTuyaOS3](https://github.com/tuya-cloudcutter/UnTuyaOS3)** et **[kuba2k2](https://github.com/kuba2k2)** (LibreTiny), pour la porte d'entrée par le Wi-Fi ;
- **[seb5594](https://github.com/seb5594)**, pour les outils Home Assistant ;
- **[ESPHome](https://esphome.io)**, pour tout le reste.

<sub>Projet indépendant, sans lien avec Action, LSC, Eurodomest ou Tuya. « Ambilight » est une marque de Philips ; ici, c'est le nom d'un réglage du firmware.</sub>
