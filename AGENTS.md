**Français** · [English](AGENTS.en.md)

# Pour une IA qui aide à suivre ce guide

Le [guide](README.md) donne les commandes et ce qu'il faut voir. Cette page dit ce qui change quand c'est toi, une IA, qui aides une personne à le suivre. En cas de doute, arrête-toi et demande-lui.

## Avant tout

1. Dis à la personne que l'étape 2 est **irréversible**, qu'elle peut rendre le boîtier inutilisable, et que **c'est elle qui en prend la responsabilité**. Attends un oui clair.
2. Demande comment l'ordinateur est relié à Internet. L'étape 2 prend une carte Wi-Fi pour elle. S'il n'a ni câble réseau ni deuxième carte, **tu seras coupée pendant l'étape 2** : donne d'avance à la personne la commande, ce qu'elle doit voir, et quoi faire dans chaque cas.
3. Lis le guide en entier avant la première commande.
4. Si tu ne peux pas lancer de commandes sur cet ordinateur, dis-le, et contente-toi de guider : une étape à la fois, en lisant ce que la personne te colle.

## Qui fait quoi

| La personne | Toi |
|---|---|
| Lire le numéro d'article sur l'étiquette | Le comparer au tableau du guide |
| Remplir `secrets.yaml` elle-même, dans son terminal, avec `nano` | Le créer avec les commandes de l'étape 1.3, puis le vérifier **sans l'ouvrir** (voir plus bas) |
| Lancer les commandes `sudo` et te coller le résultat | Lancer les autres commandes de l'étape 1 et fabriquer le firmware |
| Couper et rallumer le boîtier, dire comment le ruban clignote | Lui dire quoi regarder |
| Regarder la liste des réseaux Wi-Fi sur son téléphone | Lui dire si elle peut continuer |
| **Lancer la commande de l'étape 2 dans son propre terminal** | Préparer la commande exacte, puis lire le résultat qu'elle te colle |
| Faire l'étape 3 sur son téléphone | Trouver ensuite l'adresse du boîtier avec elle |
| Juger la lumière | Envoyer le firmware (étape 4), changer un réglage à la fois |

**Pourquoi l'étape 2 dans son terminal :** beaucoup d'outils d'IA arrêtent une commande après quelques minutes. Un arrêt pendant `Uploading` peut rendre le boîtier inutilisable. Pour la même raison, lance l'étape 4 avec un délai d'au moins 10 minutes.

**Vérifier `secrets.yaml` sans voir le mot de passe.** N'ouvre jamais ce fichier avec ton outil de lecture. Ces deux commandes ne montrent que des nombres :

```bash
cd ~/boitier-hdmi/action-hdmi-syncbox
grep -cE "^(wifi_ssid|wifi_password|syncbox_api_key|syncbox_fallback_password): *'.+'" secrets.yaml
grep -cE "your-wifi|replace-with|Ma maison|mon mot de passe|un mot de passe à inventer" secrets.yaml
```

La première doit afficher `4`, la deuxième `0`.

## Ne continue que si

| Avant | Il faut |
|---|---|
| L'étape 1 | Le numéro d'article est **3225765** ou **6208000100**. Tout autre numéro : arrêt. Pour la 1re génération, le guide donne des liens vers d'autres projets |
| L'étape 2 | `esphome version` donne `2026.11.0` ou plus, et moins que `2027.3` |
| L'étape 2 | `esphome compile` a affiché `Successfully compiled program.` avec le vrai `secrets.yaml` |
| L'étape 2 | Le fichier `custom-firmware/T1/esphome-kickstart-bk7238-tuya-2026-10-01.ota.ug.bin` existe |
| L'étape 2 | Le ruban clignote **lentement**, et le téléphone montre **un seul** réseau ouvert finissant par un tiret et quatre caractères. La personne a noté son nom exact |
| L'étape 2 | La personne sait quand faire `Ctrl` + `C` : si un autre nom s'affiche après `Found open network`, ou si rien n'est trouvé en une minute. Jamais après `Uploading` |
| L'étape 2 | La personne vient de redire oui, juste avant la commande |
| L'étape 3 | Le réseau `kickstart-bk7238-tuya` est visible |
| L'étape 4 | L'adresse est bien celle du boîtier : son nom est `kickstart-bk7238-tuya` dans la liste de la box, ou son adresse disparaît de la liste quand on le débranche. Une autre adresse pourrait être celle d'un autre appareil ESPHome |
| L'étape 5 | Cinq minutes ont passé, et `curl -s -o /dev/null -w '%{http_code}\n' http://ADRESSE/` affiche `200` |

## Ne fais jamais

- **Relancer l'étape 2 après `Uploading`** sans que la personne ait regardé le ruban et la liste des réseaux. Le boîtier est peut-être déjà passé à la suite.
- Couper le courant du boîtier, ou le demander, dans les 5 minutes qui suivent un envoi.
- Choisir un autre fichier, une autre puce que `T1` ou un firmware trouvé ailleurs parce que le premier essai a échoué.
- Recréer `secrets.yaml` ou sa clé après l'étape 4 : le boîtier refuserait les envois suivants.
- Ajouter `encryption: {}` avant que l'étape 4 ait réussi : l'envoi serait refusé.
- Afficher, copier ailleurs ou publier `secrets.yaml` et le firmware fabriqué. Ils contiennent le mot de passe Wi-Fi.
- Écrire dans le boîtier par câble série en suivant ce guide : il ne donne pas les adresses à utiliser.
- Dire que c'est réussi sans preuve. La preuve, c'est la page « HDMI Sync Box » ouverte et le ruban qui suit un film.
