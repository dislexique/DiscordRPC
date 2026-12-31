# DiscordRPC

Personnalise ton activité Discord (Rich Presence) depuis une petite application Windows.

## Fonctionnalités

- Textes, images et jusqu’à deux boutons personnalisés
- Types d’activité : Joue à, Écoute, Regarde, Participe à
- Temps écoulé et aperçu en direct
- Réglages sauvegardés dans `%APPDATA%\DiscordRPC`

## Installation

Télécharge `DiscordRPC-Setup.exe` depuis la page **Releases** du dépôt, puis lance-le.
L’exécutable n’étant pas signé, Windows SmartScreen peut afficher un avertissement.

## Utilisation

1. Crée une application sur le [portail développeur Discord](https://discord.com/developers/applications).
2. Copie son **Application ID** dans DiscordRPC.
3. Ouvre Discord sur ton ordinateur et active le partage d’activité.
4. Remplis les champs, puis clique sur **Lancer**. Laisse le logiciel ouvert.

Tes propres boutons peuvent ne pas réagir à tes clics : teste-les avec un ami.

## Depuis le code source

Avec Python 3.10 ou plus :

```
pip install -r requirements.txt
python discordrpc.py
```

## Compiler l’installateur

Sous Windows, installe Python et [Inno Setup 6](https://jrsoftware.org/isdl.php), puis lance `build.bat`.

Sur GitHub, un tag `v*` (par exemple `v1.0.0`) compile et publie automatiquement l’installateur.

---

Projet non officiel, sans affiliation avec Discord.
