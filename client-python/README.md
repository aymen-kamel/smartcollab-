# SmartCollab Python Client

Interface client Python pour SmartCollab, remplaçant le client JavaFX.

## Prérequis

- Python 3.7 ou supérieur
- tkinter (inclus avec Python standard)

## Installation

Aucune installation de dépendances externe requise. Tous les modules utilisés font partie de la bibliothèque standard Python.

## Utilisation

### 1. Démarrer les serveurs Java

Avant de lancer le client Python, assurez-vous que les serveurs Java sont démarrés :

1. **ActiveMQ** (port 61616)
2. **TCP Server** (port 5000) - requis
3. **Cursor UDP Server** (port 6000) - optionnel

### 2. Lancer le client Python

```bash
cd client-python
python main.py
```

Ou sous Windows :
```bash
cd client-python
python main.py
```

## Fonctionnalités

- **Dessin sur canvas** : Cliquez et glissez pour dessiner
- **Bouton Clear** : Efface le canvas et envoie une action CLEAR au serveur
- **Connexion TCP** : Se connecte automatiquement au serveur TCP sur localhost:5000
- **Envoi UDP** : Envoie les positions du curseur via UDP sur le port 6000
- **Réception en temps réel** : Reçoit et affiche les actions des autres clients

## Structure

- `main.py` : Point d'entrée de l'application
- `canvas_view.py` : Interface graphique et logique de dessin
- `udp_cursor_sender.py` : Gestion de l'envoi UDP des positions du curseur

