# SmartCollab - Application de Collaboration en Temps Réel

## 📋 Description

SmartCollab est une application de dessin collaboratif en temps réel permettant à plusieurs utilisateurs de dessiner simultanément sur un canvas partagé. Le projet utilise une architecture multi-modules Maven avec différents protocoles de communication (TCP, UDP, RMI, JMS, CORBA).

## 🏗️ Architecture du Projet

```
smartcollab/
├── pom.xml                     (Parent Maven - gestion des modules)
├── common/                     (Module commun - DTOs partagés)
│   ├── pom.xml
│   └── src/main/java/com/smartcollab/common/
│       ├── model/
│       │   ├── Action.java      (DRAW, ERASE, CLEAR)
│       │   ├── Point.java       (Coordonnées x, y)
│       │   └── Cursor.java      (Position curseur)
│       └── CommonConstants.java
│
├── server-core/                (Serveur TCP + JMS)
│   ├── pom.xml
│   └── src/main/java/com/smartcollab/server/
│       └── TcpServer.java       (Port 5000 - Broadcast actions)
│
├── client-javafx/              (Client JavaFX)
│   ├── pom.xml
│   └── src/main/java/com/smartcollab/client/
│       ├── MainApp.java
│       └── CanvasView.java      (Interface graphique)
│
├── client-python/              (Client Python - Alternative)
│   ├── main.py
│   ├── canvas_view.py
│   └── udp_cursor_sender.py
│
├── cursor-service/              (Service UDP pour curseurs)
│   ├── pom.xml
│   └── src/main/java/com/smartcollab/cursor/
│       ├── CursorUdpServer.java (Port 6000)
│       └── UDPCursorSender.java
│
├── rmi-services/                (Authentification RMI)
│   ├── pom.xml
│   └── src/main/java/com/smartcollab/rmi/
│       ├── AuthService.java
│       ├── AuthServiceImpl.java
│       └── AuthServerLauncher.java (Port 1099)
│
├── jms-workers/                 (Consommateur JMS)
│   ├── pom.xml
│   └── src/main/java/com/smartcollab/jms/
│       └── JmsConsumerWorker.java (Topic: board.actions)
│
├── corba-modules/               (Module CORBA)
│   ├── pom.xml
│   └── idl/
│       └── ShapeRecognizer.idl
│
└── docker/
    └── docker-compose.yml       (ActiveMQ - Port 61616)
```

## 🚀 Technologies Utilisées

- **Java 11** - Langage principal
- **Python 3** - Client alternatif
- **Maven** - Gestion des dépendances
- **JavaFX** - Interface graphique Java
- **Tkinter** - Interface graphique Python
- **ActiveMQ** - Message broker JMS
- **Jackson** - Sérialisation JSON
- **RMI** - Remote Method Invocation
- **CORBA** - JacORB
- **Docker** - Containerisation ActiveMQ

## 📦 Modules et Responsabilités

### 1. **common** - Module Commun
- **Rôle** : Contient les DTOs (Data Transfer Objects) partagés
- **Classes** :
  - `Action` : Représente une action (DRAW, ERASE, CLEAR)
  - `Point` : Coordonnées x, y
  - `Cursor` : Position du curseur normalisée

### 2. **server-core** - Serveur TCP
- **Rôle** : Serveur central qui gère les connexions clients
- **Fonctionnalités** :
  - Écoute sur le port **5000**
  - Reçoit les actions des clients
  - Broadcast les actions à tous les clients connectés
  - Publie les actions sur JMS (topic `board.actions`)

### 3. **client-javafx** - Client Java
- **Rôle** : Interface graphique JavaFX
- **Fonctionnalités** :
  - Canvas de dessin interactif
  - Sélection de couleur (8 couleurs + personnalisée)
  - Slider d'épaisseur (1-20px)
  - Mode Draw/Eraser
  - Connexion TCP au serveur
  - Réception en temps réel des actions

### 4. **client-python** - Client Python
- **Rôle** : Alternative au client JavaFX
- **Fonctionnalités** : Identiques au client JavaFX
- **Avantages** : Plus léger, pas besoin de JavaFX

### 5. **cursor-service** - Service UDP
- **Rôle** : Gestion des positions de curseur
- **Fonctionnalités** :
  - Serveur UDP sur le port **6000**
  - Envoi des positions de curseur en temps réel
  - Broadcast des positions aux clients

### 6. **rmi-services** - Authentification RMI
- **Rôle** : Service d'authentification distant
- **Fonctionnalités** :
  - Registry RMI sur le port **1099**
  - Méthodes `login()` et `logout()`
  - Gestion des sessions utilisateurs

### 7. **jms-workers** - Consommateur JMS
- **Rôle** : Consommation des messages JMS
- **Fonctionnalités** :
  - Écoute le topic `board.actions`
  - Log toutes les actions reçues
  - Prêt pour persistance (DB/fichier)

### 8. **corba-modules** - Module CORBA
- **Rôle** : Reconnaissance de formes via CORBA
- **Fonctionnalités** :
  - IDL pour ShapeRecognizer
  - Interface pour reconnaître des formes à partir de points

## 🔧 Installation et Configuration

### Prérequis

1. **Java JDK 11+**
2. **Maven 3.6+**
3. **Python 3.7+** (pour le client Python)
4. **Docker** (pour ActiveMQ) - Optionnel

### Installation

1. **Cloner/Extraire le projet**
   ```bash
   cd PROJET_DAR
   ```

2. **Build du projet Maven**
   ```bash
   mvn clean install
   ```
   (Ou dans IntelliJ : Clic droit sur pom.xml → Maven → Reload Project)

3. **Démarrer ActiveMQ** (Optionnel mais recommandé)
   ```bash
   cd docker
   docker compose up -d
   ```
   ActiveMQ sera disponible sur :
   - Port **61616** (JMS)
   - Port **8161** (Web Console - admin/admin)

## 🎮 Utilisation

### Ordre de Démarrage Recommandé

1. **ActiveMQ** (si utilisé)
   ```bash
   cd docker
   docker compose up -d
   ```

2. **Serveur TCP** (REQUIS)
   - Dans IntelliJ : Run `TcpServer.main()`
   - Ou en ligne de commande :
     ```bash
     cd server-core
     mvn exec:java -Dexec.mainClass=com.smartcollab.server.TcpServer
     ```
   - Vérifier : "TCP server listening on 5000"

3. **Serveur UDP Cursor** (Optionnel)
   - Dans IntelliJ : Run `CursorUdpServer.main()`
   - Vérifier : "UDP Cursor server listening on 6000"

4. **JMS Consumer Worker** (Optionnel)
   - Dans IntelliJ : Run `JmsConsumerWorker.main()`
   - Vérifier : "JMS consumer started."

5. **RMI Auth Server** (Optionnel)
   - Dans IntelliJ : Run `AuthServerLauncher.main()`
   - Vérifier : "RMI AuthService bound"

6. **Clients** (Un ou plusieurs)
   
   **Client JavaFX :**
   - Dans IntelliJ : Run `MainApp.main()`
   - Ou : `mvn -pl client-javafx javafx:run`
   
   **Client Python :**
   ```bash
   cd client-python
   python main.py
   ```
   Ou double-clic sur `run.bat` (Windows)

### Fonctionnalités de l'Interface

#### Barre d'Outils

1. **Clear All** : Efface tout le canvas et notifie les autres clients
2. **Draw** : Mode dessin (vert)
3. **Eraser** : Mode gomme (rouge)
4. **Couleurs** : 8 boutons de couleur + sélecteur personnalisé
5. **Thickness** : Slider de 1 à 20 pixels
6. **Status** : Affiche l'utilisateur et l'état de connexion

#### Canvas

- **Dessiner** : Clic-glisser pour dessiner
- **Effacer** : Activez "Eraser" puis dessinez
- **Défilement** : Scrollbars ou molette de souris
- **Taille** : Canvas 1200x800 (scrollable jusqu'à 2000x2000)

## 🔄 Flux de Communication

### 1. Connexion Client → Serveur
```
Client → TCP Socket (localhost:5000) → TcpServer
```

### 2. Envoi d'Action
```
Client dessine → Action (JSON) → TcpServer → Broadcast à tous les clients
                                      ↓
                                  JMS Topic (board.actions)
                                      ↓
                              JmsConsumerWorker (log/persist)
```

### 3. Réception d'Action
```
TcpServer → Broadcast → Tous les clients → Affichage sur canvas
```

### 4. Position Curseur
```
Client → UDP (localhost:6000) → CursorUdpServer → Log/Broadcast
```

## 📡 Protocoles de Communication

| Protocole | Port | Usage | Module |
|-----------|------|-------|--------|
| **TCP** | 5000 | Actions de dessin | server-core |
| **UDP** | 6000 | Positions curseur | cursor-service |
| **RMI** | 1099 | Authentification | rmi-services |
| **JMS** | 61616 | Message queue | jms-workers |
| **CORBA** | Variable | Reconnaissance formes | corba-modules |

## 🧪 Tests et Démonstration

### Test Basique

1. Démarrer le serveur TCP
2. Lancer 2 clients (Python ou JavaFX)
3. Dessiner dans un client → Vérifier dans l'autre
4. Cliquer "Clear" → Vérifier que les deux se vident

### Test Multi-Clients

1. Démarrer le serveur TCP
2. Lancer 3+ clients
3. Tous dessinent simultanément
4. Vérifier que tous voient les dessins des autres

### Test JMS

1. Démarrer ActiveMQ
2. Démarrer le serveur TCP
3. Démarrer JmsConsumerWorker
4. Dessiner dans un client
5. Vérifier les logs dans JmsConsumerWorker

## 🐛 Dépannage

### "Connection refused"
- Vérifier que le serveur TCP est démarré
- Vérifier le port 5000 n'est pas utilisé

### "ActiveMQ connection failed"
- Vérifier ActiveMQ est démarré (port 61616)
- Vérifier docker compose est actif

### "JavaFX not found"
- Ajouter VM options dans IntelliJ :
  ```
  --module-path "path/to/javafx/lib" --add-modules javafx.controls,javafx.fxml
  ```
- Ou utiliser le client Python

### Les dessins n'apparaissent pas
- Vérifier les logs dans la console
- Vérifier que les deux clients sont connectés
- Vérifier que le serveur broadcast bien

## 📝 Format des Messages

### Action DRAW
```json
{
  "type": "DRAW",
  "user": "user123",
  "stroke": [
    {"x": 100, "y": 200},
    {"x": 150, "y": 250}
  ],
  "color": "blue",
  "thickness": 3,
  "timestamp": 1234567890
}
```

### Action ERASE
```json
{
  "type": "ERASE",
  "user": "user123",
  "stroke": [...],
  "color": "white",
  "thickness": 6,
  "timestamp": 1234567890
}
```

### Action CLEAR
```json
{
  "type": "CLEAR",
  "user": "user123",
  "timestamp": 1234567890
}
```

## 🔮 Améliorations Futures

- [ ] Persistance des actions (base de données)
- [ ] Replay des actions
- [ ] Reconnaissance de formes (CORBA)
- [ ] Chat textuel
- [ ] Gestion des utilisateurs (RMI)
- [ ] Sauvegarde/Chargement de dessins
- [ ] Export PNG/PDF
- [ ] Formes prédéfinies (cercles, rectangles)

## 👥 Auteurs

Projet développé dans le cadre du cours Java 2 - Séance 1

## 📄 Licence

Ce projet est à des fins éducatives.

---

**Note** : Ce projet démontre l'utilisation de multiples protocoles de communication (TCP, UDP, RMI, JMS, CORBA) dans une application collaborative en temps réel.

