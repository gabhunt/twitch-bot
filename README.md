# Twitch Stream Monitor

Petite application Windows (Python + interface sombre) qui surveille une chaîne Twitch **en lecture seule**, via l'API officielle Twitch (Helix).

![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![Windows](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6) ![API](https://img.shields.io/badge/API-Twitch%20Helix-9146FF)

> **Note** : ce dépôt contenait auparavant un « viewer bot » (faux spectateurs avec Selenium et des proxys). Ce code a été retiré : il enfreint les conditions d'utilisation de Twitch et peut faire bannir la chaîne. Ce projet le remplace par un outil de suivi légitime.

---

## Ce que fait l'application

| Fonction | Détail |
| --- | --- |
| Savoir si une chaîne est en direct | Affiche **EN DIRECT** ou **HORS LIGNE** |
| Infos du live | Titre, catégorie (jeu), heure de début, nombre de spectateurs **tel que Twitch le donne** |
| Ouvrir la chaîne | Un clic ouvre `twitch.tv/<chaîne>` dans ton navigateur |
| Retenir tes réglages | Le nom de la chaîne et le Client ID sont enregistrés dans `%USERPROFILE%\.twitch_stream_tool\settings.json` |
| Protéger ton secret | Le **Client Secret n'est jamais enregistré** : il reste en mémoire, le temps de la vérification |

Ce que l'application **ne fait pas** : elle ne crée pas de faux spectateurs, n'utilise pas de proxys, ne pilote aucun navigateur et ne demande jamais ton mot de passe Twitch.

---

## Ce qu'il faut installer

1. **Windows 10 ou 11**
2. **Python 3.10 ou plus récent** : https://www.python.org/downloads/
   - Pendant l'installation, coche **« Add python.exe to PATH »**.
   - Laisse coché le **« py launcher »** (installé par défaut) : `run.bat` s'en sert.
   - Vérifie dans un terminal : `py --version`.
3. **Une application Twitch (gratuite)** pour obtenir un *Client ID* et un *Client Secret* (étape 1 du tuto).

La seule bibliothèque Python utilisée est `requests` : `run.bat` l'installe tout seul.

---

## Tuto pas à pas

### Étape 1 : créer ton application Twitch (5 min, à faire une fois)

1. Connecte-toi sur https://dev.twitch.tv/console/apps.
   La **double authentification** doit être activée sur ton compte Twitch (*Paramètres → Sécurité et confidentialité*).
2. Clique **Register Your Application** et remplis :

   | Champ | Valeur |
   | --- | --- |
   | Name | un nom unique, ex. `MonStreamMonitor` |
   | OAuth Redirect URLs | `http://localhost` puis **Add** |
   | Category | `Analytics Tool` (ou `Other`) |
   | Client Type | `Confidential` |

3. Clique **Create**, puis **Manage** sur l'application.
4. Copie le **Client ID**, puis clique **New Secret** et copie le **Client Secret**.
   Le secret ne s'affiche qu'une fois : garde-le dans un endroit sûr. Si tu le perds, clique de nouveau **New Secret**.

### Étape 2 : télécharger l'application

- Va sur la page **[Releases](../../releases/latest)**, télécharge le `.zip` puis fais *clic droit → Extraire tout*.
- Ou, avec Git : `git clone https://github.com/gabhunt/twitch-bot.git`

### Étape 3 : lancer l'application

Double-clique sur **`run.bat`**.

Au premier lancement, il crée un environnement Python isolé (`.venv`) et installe `requests` : compte environ 30 secondes. Les lancements suivants sont plus rapides.

Si Windows affiche *« Windows a protégé votre ordinateur »*, clique **Informations complémentaires → Exécuter quand même** : c'est un simple script de lancement.

### Étape 4 : s'en servir

1. **Chaîne Twitch** : le pseudo de la chaîne, ex. `zerator` (le `@` est retiré automatiquement).
2. **Client ID** et **Client Secret** : ceux de l'étape 1.
3. Clique **Vérifier le live** :
   - **EN DIRECT** : titre, catégorie, nombre de spectateurs et heure de début s'affichent.
   - **HORS LIGNE** : la chaîne ne stream pas en ce moment.
4. **Ouvrir la chaîne** : ouvre la chaîne dans ton navigateur.
5. **Enregistrer la chaîne et le Client ID** : tu n'auras plus à les retaper. Seul le secret sera à recoller à chaque ouverture.

---

## En cas de problème

| Message | Solution |
| --- | --- |
| `Python 3 est requis` | Installe Python (voir plus haut) puis relance `run.bat`. |
| `Authentification Twitch impossible : 400/403` | Client ID ou Client Secret faux : recopie-les, ou génère un nouveau secret. |
| `Erreur API Twitch` | Problème de connexion internet ou Twitch indisponible : réessaie plus tard. |
| Toujours **HORS LIGNE** alors que la chaîne est en live | Vérifie l'orthographe du pseudo (celui de l'URL `twitch.tv/<pseudo>`). |
| L'installation échoue derrière un proxy d'entreprise | Lance à la main (section suivante) pour voir l'erreur complète de `pip`. |

---

## Lancement manuel (pour les développeurs)

```bat
py -3 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m app.main
```

## Structure du projet

```text
app/
  main.py        point d'entrée
  ui.py          interface graphique (Tkinter, thème sombre)
  twitch_api.py  client API Twitch Helix en lecture seule
  config.py      réglages locaux (chaîne + Client ID, sans le secret)
requirements.txt
run.bat          installation + lancement en un double-clic
```

## Sécurité

- Ne publie jamais ton Client Secret (ni dans un commit, ni dans une capture d'écran).
- L'application utilise un jeton d'application (`client_credentials`) : elle ne peut **que lire** des données publiques. Elle n'a aucun accès à ton compte, à ton chat ni à tes paramètres.
