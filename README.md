**Français** · [English](README.en.md)

# Libérer le boîtier HDMI d'Action, sans l'ouvrir

![Une télé dont la lumière déborde sur le mur, avec le boîtier HDMI posé dessous](images/accueil.png)

Le boîtier « HDMI Sync Box » d'Action allume un ruban derrière ta télé, aux couleurs de l'image. D'origine, il dépend d'une appli et d'un compte en ligne.

Ce guide remplace son programme interne (son **firmware**) par un programme libre. **Pas de vis, pas de soudure : tout passe par le Wi-Fi.** Ensuite, le boîtier se règle depuis une simple page web, chez toi.

**C'est pour toi si** tu sais copier une commande dans un terminal et choisir un réseau Wi-Fi sur ton téléphone. Chaque étape te dit ce que tu dois voir, et quoi faire si tu vois autre chose.

> [!IMPORTANT]
> **Tu fais cette modification sous ta seule responsabilité.** Elle peut rendre le boîtier inutilisable (on dit « briqué »). Si cela arrive, les auteurs de ce guide et des outils n'en sont pas responsables et ne te doivent rien, et la garantie ne jouera sans doute plus. Ne la fais que sur un boîtier à toi, et que tu acceptes de perdre.

> [!TIP]
> **Tu préfères qu'une IA fasse le travail avec toi ?** Il existe un [guide écrit pour elle](AGENTS.md). Il faut une IA qui peut lancer des commandes sur ton ordinateur, comme Claude Code ou Codex. Donne-lui l'adresse de cette page et dis-lui : « Lis README.md et AGENTS.md en entier, puis fais ce guide avec moi. » Elle prépare et vérifie, mais tu gardes les gestes sur le boîtier et la commande irréversible. Une IA qui ne sait que discuter peut aussi te guider, sans rien lancer.

---

## Avant de commencer

### Est-ce le bon boîtier ?

Regarde le numéro d'article sur l'emballage ou l'étiquette :

| Numéro d'article | Ce guide |
|---|---|
| **3225765** (Action, LSC) ou **6208000100** (Eurodomest) | ✅ Oui, c'est la 2ᵉ génération |
| 3017060 ou 6204000100 | ❌ Non, c'est la 1ʳᵉ génération, avec une autre puce : [voir les autres projets](#pour-le-boîtier-de-1re-génération) |
| 3207950 | ❌ Très probablement la 1ʳᵉ génération aussi : il a [le même mode d'emploi](<https://help.calex.eu/hc/nl/articles/25297294810781>) que le 6204000100 |
| Un autre numéro | ✋ Arrête-toi : nous ne savons pas quelle puce il contient |

Vérifie-le bien : l'outil de l'étape 2 ne sait pas reconnaître la puce à ta place.

### Pour le boîtier de 1re génération

Le firmware de ce guide est fait pour la puce BK7238. L'ancien boîtier a une BK7231N : **ne lui envoie rien d'ici**, il pourrait ne plus démarrer. D'autres projets existent pour lui :

| Projet | Sans l'ouvrir ? | Le ruban suit l'image du boîtier ? |
|---|---|---|
| [Le guide de NassimDIB](https://github.com/NassimDIB/hdmi-sync-box-ambilight/blob/main/README.fr.md), en français | Oui, par le Wi-Fi | Non : les couleurs viennent d'un autre logiciel, Hyperion. Son auteur l'utilise avec une télé LG |
| [AmbiHack](https://github.com/DeadMonkey428/AmbiHack), en anglais | Non : il faut souder une carte ESP32 à la place du module Wi-Fi | Oui. Le projet est encore en travaux |
| [Le firmware tout prêt de seb5594](<https://github.com/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection/releases/tag/3017060-eurodomest-hdmi-sync-box>), en anglais | Oui, si le boîtier accepte l'envoi par le Wi-Fi | Sa page ne le dit pas |

Nous n'avons essayé aucun des trois : suis leurs consignes, pas les nôtres.

### Ce que tu gagnes, ce que tu perds

| Tu gagnes | Tu perds |
|---|---|
| Une page de réglages chez toi, sans compte ni cloud | L'appli d'origine : elle ne marchera plus |
| Bien plus de réglages de couleur et de lumière | Le retour au programme d'origine : on ne peut pas le sauvegarder sans ouvrir |
| Home Assistant, HyperHDR et Hyperion, si tu les utilises | Sans doute la garantie |

**À savoir avant de te lancer :**
- Un boîtier « briqué » ne répond plus du tout. Il faut alors l'ouvrir et souder pour essayer de le réparer.
- Notre boîtier tourne avec ce firmware **et [nos ajouts](firmware/)**. Sans les ajouts, comme dans ce guide, nous l'avons fabriqué sans erreur, mais jamais envoyé à un boîtier. Son auteur, lui, l'a installé par le Wi-Fi sur ce modèle.

Si le boîtier te plaît tel quel, tu peux t'arrêter là. Il n'y a rien d'urgent à changer.

### Ce qu'il te faut

- **Le boîtier, jamais relié à l'appli d'origine.** L'appli peut proposer une mise à jour qui ferme la porte utilisée ici. S'il y est déjà, tu peux essayer quand même : si la porte est fermée, son programme n'est pas remplacé.
- **Un ordinateur avec le Wi-Fi, sous Ubuntu 24.04, Debian 13 ou plus récent.** Le plus confortable : l'ordinateur sur câble réseau, et une clé Wi-Fi USB rien que pour le boîtier.
- **[Docker Engine](https://docs.docker.com/engine/install/)** sur cet ordinateur. Pas Docker Desktop, qui ne peut pas prêter la clé Wi-Fi.
- **Un téléphone.**
- **Un réseau Wi-Fi en 2,4 GHz.** Le boîtier ne voit pas le 5 GHz. Presque toutes les box font les deux.

L'étape 2 prend le Wi-Fi de l'ordinateur pour elle. Sans câble réseau, il n'aura plus Internet : ouvre ce guide sur ton téléphone, et travaille devant l'ordinateur, pas à distance.

<details>
<summary>Je n'ai pas Linux</summary>

- **Avec Home Assistant :** l'[appli UnTuyaOS3 de seb5594](https://github.com/seb5594/Home-Assistant-UnTuyaOS3-App) fait l'étape 2. Il lui faut Home Assistant OS ou Supervised, relié par câble, une clé Wi-Fi USB libre, et l'appli WiFi App Helper du même auteur.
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

ESPHome fabrique le nouveau firmware. Dans un terminal :

```bash
sudo apt update
sudo apt install git iw openssl python3-venv
python3 --version
```

**Tu dois voir** `Python 3.12` ou plus. Si c'est moins, ton système est trop ancien : mets-le d'abord à jour. Ensuite :

```bash
mkdir -p ~/boitier-hdmi && cd ~/boitier-hdmi
python3 -m venv outils
source outils/bin/activate
pip install "esphome>=2026.11.0,<2027.3"
esphome version
```

**Tu dois voir** un numéro de version, `2026.11.0` ou plus.

**Garde la limite `<2027.3`.** Le premier envoi, à l'étape 4, n'est pas chiffré, et ESPHome annonce qu'il le refusera d'office à partir de cette version.

### 1.3 Récupère le firmware libre

Il est écrit par **vevsvevs**, d'après le travail de **matiserv** :

```bash
git clone https://github.com/vevsvevs/action-hdmi-syncbox
cd action-hdmi-syncbox
git checkout --quiet 2786fc5
cp secrets.yaml.example secrets.yaml
sed -i "s|^syncbox_api_key:.*|syncbox_api_key: '$(openssl rand -base64 32)'|" secrets.yaml
```

La troisième ligne choisit la version exacte que nous avons utilisée. La dernière écrit une clé au hasard dans `secrets.yaml`. Ouvre ce fichier avec `nano secrets.yaml` et remplis **les trois autres lignes** :

```yaml
wifi_ssid: 'Ma maison'                      # le nom exact de ton Wi-Fi 2,4 GHz
wifi_password: 'mon mot de passe Wi-Fi'
syncbox_api_key: '…'                        # déjà remplie, n'y touche pas
syncbox_fallback_password: 'un mot de passe à inventer, 8 caractères au moins'
```

Pour enregistrer et sortir : `Ctrl` + `O`, `Entrée`, puis `Ctrl` + `X`. Garde les apostrophes droites autour de chaque valeur. Si ton mot de passe contient lui-même une apostrophe, écris-la deux fois : `'l''été'`.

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
git checkout --quiet 14b56c3
sudo docker compose version
sudo docker compose build
```

**Tu dois voir** un numéro de version, puis la construction qui se termine sans erreur. Si `sudo docker compose version` est refusé, reprends l'installation de Docker Engine.

Puis cherche le nom de ta clé Wi-Fi :

```bash
sudo iw dev | grep Interface
```

**Tu dois voir** une ligne comme `Interface wlan1` ou `Interface wlx00c0ca123456`. Note ce nom. S'il y en a deux, débranche la clé et relance la commande : le nom qui disparaît est le sien. Rebranche-la ensuite.

✅ **Tout est prêt, et le boîtier est toujours comme neuf.**

---

## Étape 2 : ouvrir la porte

Le ruban te parle. Voici ce que le nôtre a dit :

![Clignote vite : pas encore prêt. Clignote lentement : prêt. Rouge fixe : normal après l'étape 2. Suit l'image : gagné.](images/ruban-dit.png)

1. Pose le boîtier près de l'ordinateur et branche son alimentation, avec le ruban.
2. Attends qu'il **clignote lentement**. S'il clignote vite ou reste allumé, coupe et rallume son alimentation 3 fois de suite. Il en faut parfois 3 de plus.
3. **Regarde la liste des réseaux Wi-Fi sur ton téléphone**, sans t'y connecter. Tu dois voir **un seul** réseau du genre `SmartLife-XXXX` : c'est ton boîtier. Note son nom exact.

> [!WARNING]
> S'il y en a deux, ou un autre réseau sans mot de passe dont le nom finit par un tiret et quatre caractères (`-1A2B`), **ne lance rien**. C'est sans doute un autre appareil qui attend d'être associé, chez toi ou chez un voisin. L'outil prend le premier qu'il trouve, et il y mettrait ce firmware.

4. Lis cet encadré, puis lance la commande.

> [!CAUTION]
> **C'est ici que tu passes le point de non-retour.** La commande ne demande pas de confirmation : dès qu'elle trouve le boîtier, elle remplace son programme, sans sauvegarde.
>
> Tant que tu ne vois pas `Uploading`, tu peux arrêter avec `Ctrl` + `C`. **Ensuite, ne touche plus à rien** : ni au courant du boîtier, ni à la clé Wi-Fi, ni à l'ordinateur. Un envoi coupé peut rendre le boîtier inutilisable.
>
> En lançant la commande, tu acceptes ce risque : personne d'autre que toi n'en est responsable.

Remplace `wlan1` par le nom noté à l'étape 1.5 :

```bash
cd ~/boitier-hdmi/UnTuyaOS3
nmcli radio wifi on
sudo docker/run-isolated.sh wlan1 -p T1 -f custom-firmware/T1/esphome-kickstart-bk7238-tuya-2026-10-01.ota.ug.bin
```

<sub>Si `nmcli` n'existe pas chez toi, passe cette ligne.</sub>

**Regarde le nom qui s'affiche après `Found open network`.** Si ce n'est pas celui que tu as noté, fais `Ctrl` + `C` tout de suite : il reste quelques secondes avant l'envoi. Fais-le aussi si rien n'est trouvé en une minute. L'outil cherche sans fin, et pourrait finir par prendre l'appareil d'un voisin.

<details>
<summary>Ma clé Wi-Fi est refusée</summary>

Si la commande dit que le pilote ne peut pas aller dans un conteneur (`can't be moved into a container`), utilise l'autre mode de l'outil, qui pose les questions une à une :

```bash
sudo nmcli dev set wlan1 managed no
sudo docker compose run --rm untuyaos3 -i wlan1
```

La première ligne empêche l'ordinateur de reprendre la clé au milieu de l'envoi. Choisis la puce **T1**, puis le fichier `esphome-kickstart-bk7238-tuya`. Le même point de non-retour t'attend après la dernière réponse. À la fin, rends la clé à l'ordinateur :

```bash
sudo scripts/restore-network.sh wlan1
```

Ce mode est celui de la notice d'UnTuyaOS3. Nous ne l'avons pas essayé.
</details>

**Tu dois voir**, en deux minutes environ :

```text
Found open network: SmartLife-XXXX
Connected to SmartLife-XXXX
Uploading [########################################] 100.0%
OTA upload completed, but we didn't get a final confirmation packet.
```

**La dernière phrase fait peur, mais nous avons eu la même, et tout allait bien.** Elle dit seulement que le boîtier n'a pas confirmé la fin. Tu peux aussi voir `Reported OTA finished!`, qui est encore mieux. La vraie preuve arrive dans la minute qui suit :
- le ruban est **rouge et ne clignote plus** ;
- un nouveau réseau Wi-Fi est apparu : **`kickstart-bk7238-tuya`**.

Si tu vois ce réseau, le plus dur est fait. 🎉 Sinon, laisse le boîtier branché et va voir [Si ça coince](#si-ça-coince).

---

## Étape 3 : donner le Wi-Fi

![Sur le téléphone, choisis le réseau kickstart-bk7238-tuya, puis donne le nom et le mot de passe de ton Wi-Fi](images/telephone.png)

Fais cette étape tout de suite, chez toi. Ce réseau est ouvert et ton mot de passe Wi-Fi y passe sans être chiffré, mais il disparaît dès que c'est fait.

1. Sur ton téléphone, choisis le réseau **`kickstart-bk7238-tuya`**. Il n'a pas de mot de passe.
2. Si le téléphone dit qu'il n'y a pas d'Internet, reste connecté quand même.
3. Une page s'ouvre. Sinon, va toi-même sur `http://192.168.4.1`.
4. Choisis ton Wi-Fi 2,4 GHz, entre le mot de passe et enregistre.

**Tu dois voir** le réseau `kickstart-bk7238-tuya` disparaître : le boîtier est parti sur ton Wi-Fi. Remets ton téléphone sur le tien.

<sub>Les images sont des dessins : les écrans changent un peu d'un téléphone à l'autre.</sub>

---

## Étape 4 : envoyer le firmware définitif

Cherche l'adresse du boîtier dans la page de ta box Internet, à la liste des appareils connectés. Il s'y appelle `kickstart-bk7238-tuya`, et son adresse ressemble à `192.168.1.50`. Si ta box ne montre pas de noms, débranche le boîtier un instant : l'adresse qui disparaît est la sienne.

Puis, sur l'ordinateur, avec **son adresse à la place de celle de l'exemple** :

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
- **Ferme la page quand tu as fini.** Chez nous, le boîtier a mis plusieurs secondes à répondre à deux moments, et tout est revenu quand nous avons fermé une page restée ouverte sur un téléphone. C'est sans doute bien la cause : sur son boîtier, matiserv [a mesuré](https://github.com/matiserv/action-hdmi-sync-box/issues/1#issuecomment-8097040812) que chaque ligne de journal envoyée à une page ouverte occupe le programme environ 5 millièmes de seconde, ce qui peut aussi retarder le ruban.
- **La page n'a pas de mot de passe.** Toute personne sur ton Wi-Fi peut l'ouvrir. N'ouvre jamais le boîtier vers Internet, et [protège les prochains envois](#protéger-les-prochains-envois).

---

## Bien poser le ruban

### Où mettre les supports

Notre ruban mesure 258 cm. Voici comment nous l'avons posé sur une télé 55 pouces de 122 × 70 cm :

![Dix supports : cinq en haut, à 10, 35, 61, 87 et 112 cm du bord, et les autres sur les côtés, à 12, 36 et 60 cm du haut](images/supports.png)

- Commence par le support du milieu, en haut, puis va vers les coins.
- Arrondis le ruban dans les coins, ne le plie jamais.
- Télé éteinte et débranchée, nettoie les endroits à coller comme le conseille sa notice, et laisse sécher. L'alcool peut abîmer certaines coques. Chez nous, les adhésifs fournis se sont décollés : un bon double-face évite de recommencer.

### Combien de blocs sur chaque côté

Le ruban est fait de 28 blocs. Le firmware doit savoir combien tu en as à gauche, en haut et à droite. Il suppose **7, 14 et 7**. Sur notre 55 pouces, c'était **8, 12 et 8** :

![28 blocs de 3 LED : 8 à gauche, 12 en haut, 8 à droite. Le ruban commence en bas à gauche, vu de face.](images/blocs.png)

Pour changer, modifie ces lignes au début de `hdmi_syncbox.yaml`. **Le total doit faire 28.**

```yaml
  strip_leds_left: "8"
  strip_leds_top: "12"
  strip_leds_right: "8"
```

Notre ruban part d'**en bas à gauche**, vu de face. Si le tien part d'en bas à droite, change aussi ces deux lignes, un peu plus bas (nous ne l'avons pas essayé) :

```yaml
  strip_start_corner: bottom_right
  strip_direction: counter_clockwise
```

Puis fabrique et envoie, toujours avec l'adresse de ton boîtier :

```bash
cd ~/boitier-hdmi
source outils/bin/activate
cd action-hdmi-syncbox
esphome compile hdmi_syncbox.yaml && esphome upload hdmi_syncbox.yaml --device 192.168.1.50
```

### Vérifier avec la mire

Affiche [cette image](outils/mire-coins.png) en plein écran sur la télé, par le lecteur branché au boîtier. Éteins la lumière et compte les LED allumées sur un côté :

![Avec 6 LED allumées de chaque côté, c'est bien réglé. Avec 9, ajoute un bloc de chaque côté.](images/verifier.png)

| LED allumées sur un côté | À faire |
|---|---|
| 3 | 1 bloc de moins à gauche et à droite, 2 de plus en haut |
| **6** | **Rien, c'est bien réglé** |
| 9 | 1 bloc de plus à gauche et à droite, 2 de moins en haut |
| 12 | 2 blocs de plus à gauche et à droite, 4 de moins en haut, puis recompte |

Le total reste toujours à 28. Nous avons vu le 6 sur notre 55 pouces ; les autres lignes viennent d'un calcul, valable de 6 à 10 blocs par côté.

---

## Protéger les prochains envois

Pour l'instant, le boîtier accepte un nouveau firmware de toute personne sur ton Wi-Fi. Une ligne suffit pour qu'il demande ta clé.

**Ne l'ajoute qu'une fois l'étape 4 réussie** : avant, l'envoi serait refusé. Dans `hdmi_syncbox.yaml`, trouve les deux premières lignes et ajoute la troisième, avec ses quatre espaces :

```yaml
ota:
  - platform: esphome
    encryption: {}
```

Puis fabrique et envoie, avec les commandes de [la partie sur les blocs](#combien-de-blocs-sur-chaque-côté). C'est ce que nous avons fait chez nous.

**Garde une copie de `secrets.yaml`, et ne recommence plus l'étape 1.3.** Elle créerait une autre clé, et sans la bonne, le boîtier refuse tout nouvel envoi par le Wi-Fi.

---

## Si ça coince

Respire : la plupart des soucis se règlent en recommençant une étape.

![Trois cas : l'étape 2 ne part pas, le programme n'a pas été remplacé. Le Wi-Fi est mauvais, le boîtier ouvre son réseau de secours. Plus aucune réponse, il reste le câble série.](images/secours.png)

| Tu vois | Essaie |
|---|---|
| L'étape 2 ne trouve pas de réseau `SmartLife-XXXX` | Le boîtier clignote-t-il **lentement** ? Rapproche-le, et vérifie le nom de ta clé Wi-Fi |
| L'étape 2 s'arrête avant `Uploading` | Le programme n'a pas été remplacé, mais l'association a pu changer. Remets le boîtier en clignotement lent, comme au début de l'étape 2, et relance. Si ça échoue toujours, son firmware d'usine est peut-être trop récent |
| L'étape 2 se coupe pendant `Uploading` | Cherche d'abord le réseau `kickstart-bk7238-tuya`. S'il est là, continue à l'étape 3. Sinon, regarde si le boîtier clignote encore et relance |
| L'étape 2 est arrivée à 100 %, mais aucun réseau `kickstart-bk7238-tuya` | Laisse le boîtier branché 5 minutes et cherche encore. Toujours rien ? Remets-le en clignotement lent et relance l'étape 2, une seule fois. Nous n'avons pas eu ce cas : si ça ne change rien, ouvre une « issue » avant d'aller plus loin |
| La clé Wi-Fi a disparu de l'ordinateur | Débranche-la et rebranche-la. La nôtre est revenue seule après quelques minutes |
| `esphome` est introuvable | Le terminal a été fermé. Relance `cd ~/boitier-hdmi`, puis `source outils/bin/activate` |
| Le réseau `kickstart-bk7238-tuya` revient après l'étape 3 | Le mot de passe est faux, ou c'est un réseau 5 GHz. Recommence l'étape 3 |
| Plus rien après l'étape 4 | Attends 5 minutes, puis cherche le réseau `hdmi-syncbox-fallback`. Son mot de passe est celui que tu as inventé à l'étape 1.3. Connecte-toi, ouvre `http://192.168.4.1` et corrige le Wi-Fi. Corrige aussi `secrets.yaml`, sinon l'erreur reviendra au prochain envoi |
| La page marche, mais le ruban reste éteint | Vérifie que **TV Backlight** est allumé et que la liste affiche **Ambilight** |
| Le ruban reste blanc quand la télé est éteinte | C'est le comportement prévu : sans image, il montre sa couleur fixe. Un appui court sur le bouton du boîtier l'éteint, un autre le rallume |
| Les couleurs du ruban sont ternes pendant un film HDR | C'est sans doute une limite du firmware, pas une panne. Un film HDR code ses couleurs autrement ([mesure de matiserv](https://github.com/matiserv/action-hdmi-sync-box/issues/1#issuecomment-8097040812)), et le firmware les lit comme celles d'un film ordinaire. Si ton lecteur le permet, essaie le film sans HDR |
| Tout est déréglé | Bouton du boîtier tenu 10 secondes : il oublie les réglages faits sur sa page et revient au Wi-Fi écrit dans `secrets.yaml` |

**Et si plus rien ne répond ?** Il reste la réparation par câble série, boîtier ouvert, avec quelques soudures. Nous ne l'avons jamais faite. [matiserv](https://github.com/matiserv/action-hdmi-sync-box) montre où brancher les fils, mais n'utilise pas les adresses d'écriture de son exemple : elles sont faites pour une autre définition de carte, [comme matiserv nous l'a confirmé](https://github.com/matiserv/action-hdmi-sync-box/issues/1#issuecomment-8097040812). Demande de l'aide avant d'écrire quoi que ce soit.

**Tu veux donner ou vendre le boîtier ?** Ton mot de passe Wi-Fi reste dedans, même après les 10 secondes sur le bouton. Change d'abord celui de ta box.

---

## Pourquoi pas de firmware tout prêt ?

Parce que le firmware fabriqué contient **ton mot de passe Wi-Fi**, lisible par qui a le fichier. Ne partage jamais le tien. Et parce qu'il renferme du code du fabricant de la puce, dont nous n'avons pas vérifié les droits de redistribution. Tu fabriques donc le tien, à l'étape 1.4 : c'est une seule commande.

Il en existe un tout prêt, sans mot de passe dedans, [chez seb5594](<https://github.com/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection/releases/tag/3225765-eurodomest-hdmi-sync-box-2nd-generation>). Nous ne l'avons pas essayé, et sa page ne dit pas si le ruban suit l'image.

---

## Ce que nous avons vraiment testé

Ce guide raconte une vraie installation, faite le 25 décembre 2026 sur **un seul boîtier** :

| | |
|---|---|
| ✅ Fait et vérifié | Les étapes 2 à 5, deux mises à jour ensuite, la pose et la mire sur une 55 pouces, un film sur Netflix |
| 🔧 Différence avec toi | Notre boîtier tourne avec le firmware de vevsvevs et [nos ajouts](firmware/), pour envoyer aussi l'image à d'autres lampes. Le sien, sans nos ajouts, est celui de ce guide : nous l'avons fabriqué sans erreur, mais pas envoyé sur un boîtier |
| ❔ Jamais essayé | Le réseau de secours, la réparation par câble, un boîtier déjà passé par l'appli d'origine, une autre taille de télé |

Ce résultat ne garantit rien pour le tien. Si tu y arrives, ou si tu bloques, ouvre une « issue » : ton essai aidera la personne suivante.

## Merci

Rien de tout ceci n'existerait sans eux :

- **[vevsvevs](https://github.com/vevsvevs/action-hdmi-syncbox)**, pour le firmware qui marche sans ouvrir le boîtier ;
- **[matiserv](https://github.com/matiserv/action-hdmi-sync-box)**, pour l'étude du boîtier et le premier firmware ;
- **[UnTuyaOS3](https://github.com/tuya-cloudcutter/UnTuyaOS3)** et **[kuba2k2](https://github.com/kuba2k2)** (LibreTiny), pour la porte d'entrée par le Wi-Fi ;
- **[seb5594](https://github.com/seb5594)**, pour les outils Home Assistant ;
- **[ESPHome](https://esphome.io)**, pour tout le reste.

## Licence

Le texte, les dessins et la mire sont sous licence [CC BY 4.0](LICENSE) : tu peux les reprendre, les traduire et les modifier, même pour les vendre, en citant ZamBoyle et ce dépôt, et en disant ce que tu as changé. Le code du dossier [firmware](firmware/) part de celui de matiserv et garde sa [licence MIT](firmware/LICENSE).

<sub>Projet indépendant, sans lien avec Action, LSC, Eurodomest ou Tuya. « Ambilight » est une marque de Philips ; ici, c'est le nom d'un réglage du firmware.</sub>
