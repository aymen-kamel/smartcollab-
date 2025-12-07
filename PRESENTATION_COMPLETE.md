# 📊 Présentation Complète - SmartCollab
## Application de Dessin Collaboratif en Temps Réel

---

## 📑 Table des Matières

1. [Vue d'Ensemble du Projet](#1-vue-densemble-du-projet)
2. [Architecture Globale](#2-architecture-globale)
3. [Module Common - DTOs Partagés](#3-module-common---dtos-partagés)
4. [Module Server-Core - Serveur TCP](#4-module-server-core---serveur-tcp)
5. [Module Client-JavaFX - Interface Graphique Java](#5-module-client-javafx---interface-graphique-java)
6. [Module Client-Python - Interface Graphique Python](#6-module-client-python---interface-graphique-python)
7. [Module Cursor-Service - Service UDP](#7-module-cursor-service---service-udp)
8. [Module RMI-Services - Authentification RMI](#8-module-rmi-services---authentification-rmi)
9. [Module JMS-Workers - Consommateur JMS](#9-module-jms-workers---consommateur-jms)
10. [Module CORBA-Modules - Reconnaissance de Formes](#10-module-corba-modules---reconnaissance-de-formes)
11. [Flux de Communication](#11-flux-de-communication)
12. [Démonstration Pratique](#12-démonstration-pratique)
13. [Conclusion et Perspectives](#13-conclusion-et-perspectives)

---

## 1. Vue d'Ensemble du Projet

### 🎯 Objectif

**SmartCollab** est une application de dessin collaboratif en temps réel permettant à plusieurs utilisateurs de dessiner simultanément sur un canvas partagé. Le projet démontre l'utilisation de multiples protocoles de communication distribués dans une architecture modulaire.

### 🎓 Objectifs Pédagogiques

- ✅ Maîtrise de l'architecture multi-modules Maven
- ✅ Implémentation de protocoles de communication variés (TCP, UDP, RMI, JMS, CORBA)
- ✅ Développement d'applications distribuées
- ✅ Gestion de la synchronisation en temps réel
- ✅ Interopérabilité entre langages (Java/Python)

### 🏗️ Architecture Générale

```
┌─────────────────────────────────────────────────────────────┐
│                    SmartCollab Architecture                  │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                │
│  │ Client 1 │  │ Client 2 │  │ Client N │                │
│  │(JavaFX/  │  │(JavaFX/  │  │(JavaFX/  │                │
│  │ Python)  │  │ Python)  │  │ Python)  │                │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘                │
│       │             │             │                        │
│       └─────────────┼─────────────┘                        │
│                     │                                        │
│              ┌──────▼──────┐                                │
│              │ TCP Server  │                                │
│              │  (Port 5000) │                                │
│              └──────┬──────┘                                │
│                     │                                        │
│       ┌─────────────┼─────────────┐                        │
│       │             │             │                          │
│  ┌────▼────┐  ┌─────▼─────┐  ┌──▼──────┐                 │
│  │  JMS    │  │   UDP     │  │   RMI   │                 │
│  │(ActiveMQ)│  │  Cursor   │  │  Auth   │                 │
│  │ Port    │  │  Port     │  │  Port   │                 │
│  │ 61616   │  │  6000     │  │  1099   │                 │
│  └─────────┘  └───────────┘  └─────────┘                 │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Architecture Globale

### 📦 Structure Multi-Modules Maven

Le projet utilise **Maven** avec un **parent POM** qui gère :
- ✅ Versions centralisées des dépendances
- ✅ Configuration commune (Java 11, encodage UTF-8)
- ✅ Build coordonné de tous les modules

**Modules du Projet :**

| Module | Rôle | Protocole Principal |
|--------|------|---------------------|
| **common** | DTOs partagés | - |
| **server-core** | Serveur central | TCP |
| **client-javafx** | Client Java | TCP |
| **client-python** | Client Python | TCP |
| **cursor-service** | Service curseur | UDP |
| **rmi-services** | Authentification | RMI |
| **jms-workers** | Consommateur messages | JMS |
| **corba-modules** | Reconnaissance formes | CORBA |

### 🔧 Technologies et Dépendances

**Backend Java :**
- Java 11
- Maven 3.6+
- Jackson 2.15.2 (JSON)
- ActiveMQ 5.17.4 (JMS)
- JacORB 3.9.0 (CORBA)
- JavaFX 17.0.2 (Interface)

**Frontend Python :**
- Python 3.7+
- Tkinter (Interface)
- Socket (Réseau)
- JSON (Sérialisation)

---

## 3. Module Common - DTOs Partagés

### 📍 Localisation
```
common/
└── src/main/java/com/smartcollab/common/
    ├── model/
    │   ├── Action.java
    │   ├── Point.java
    │   └── Cursor.java
    └── CommonConstants.java
```

### 🎯 Rôle

Le module **common** contient les **Data Transfer Objects (DTOs)** partagés entre tous les modules. C'est le module de base dont dépendent tous les autres.

### 📋 Classes Principales

#### 3.1 Action.java

**Rôle** : Représente une action de dessin (DRAW, ERASE, CLEAR)

```java
public class Action {
    public String type;        // "DRAW", "ERASE", "CLEAR"
    public String user;        // Identifiant utilisateur
    public List<Point> stroke; // Points du trait
    public String color;       // Couleur (hex ou nom)
    public int thickness;      // Épaisseur en pixels
    public long timestamp;     // Horodatage
}
```

**Types d'Actions :**
- **DRAW** : Action de dessin avec une liste de points
- **ERASE** : Action d'effacement (dessine en blanc)
- **CLEAR** : Efface tout le canvas

**Exemple JSON :**
```json
{
  "type": "DRAW",
  "user": "user123",
  "stroke": [
    {"x": 100, "y": 200},
    {"x": 150, "y": 250},
    {"x": 200, "y": 300}
  ],
  "color": "blue",
  "thickness": 3,
  "timestamp": 1703123456789
}
```

#### 3.2 Point.java

**Rôle** : Représente une coordonnée 2D

```java
public class Point {
    public double x;
    public double y;
    
    public Point() {}
    public Point(double x, double y) {
        this.x = x;
        this.y = y;
    }
}
```

**Utilisation :**
- Coordonnées absolues dans le canvas
- Liste de points pour un trait (stroke)

#### 3.3 Cursor.java

**Rôle** : Représente la position du curseur normalisée (0.0 à 1.0)

```java
public class Cursor {
    public String user;  // Identifiant utilisateur
    public double x;     // Position X normalisée (0.0-1.0)
    public double y;     // Position Y normalisée (0.0-1.0)
}
```

**Normalisation :**
- Permet l'adaptation à différentes tailles de canvas
- x = positionX / largeurCanvas
- y = positionY / hauteurCanvas

### 🔗 Dépendances

```xml
<dependency>
    <groupId>com.fasterxml.jackson.core</groupId>
    <artifactId>jackson-databind</artifactId>
    <version>${jackson.version}</version>
</dependency>
```

**Pourquoi Jackson ?**
- Sérialisation/Désérialisation JSON
- Utilisé pour envoyer/recevoir les actions via TCP

---

## 4. Module Server-Core - Serveur TCP

### 📍 Localisation
```
server-core/
└── src/main/java/com/smartcollab/server/
    └── TcpServer.java
```

### 🎯 Rôle

Le **serveur TCP** est le cœur de l'application. Il :
- ✅ Écoute les connexions clients sur le port **5000**
- ✅ Reçoit les actions de dessin
- ✅ Broadcast les actions à tous les clients connectés
- ✅ Publie les actions sur JMS pour la persistance

### 🔧 Architecture du Serveur

```
┌─────────────────────────────────────────┐
│           TcpServer                      │
├─────────────────────────────────────────┤
│  - ServerSocket (Port 5000)             │
│  - Set<ClientHandler> clients          │
│  - ExecutorService pool (50 threads)    │
│  - ObjectMapper (JSON)                  │
│  - JMS Connection/Session/Producer     │
└─────────────────────────────────────────┘
           │
           ├─── ClientHandler 1
           ├─── ClientHandler 2
           ├─── ClientHandler 3
           └─── ...
```

### 📝 Fonctionnement Détaillé

#### 4.1 Initialisation

```java
public static void main(String[] args) throws Exception {
    TcpServer server = new TcpServer();
    server.initJms();      // Connexion à ActiveMQ
    server.start();        // Démarrage du serveur
}
```

**Étapes :**
1. Création de l'instance TcpServer
2. Initialisation JMS (connexion à ActiveMQ)
3. Démarrage de l'écoute sur le port 5000

#### 4.2 Initialisation JMS

```java
private void initJms() throws Exception {
    ActiveMQConnectionFactory factory = 
        new ActiveMQConnectionFactory("tcp://localhost:61616");
    jmsConnection = factory.createConnection();
    jmsConnection.start();
    jmsSession = jmsConnection.createSession(
        false, Session.AUTO_ACKNOWLEDGE);
    Destination dest = jmsSession.createTopic("board.actions");
    producer = jmsSession.createProducer(dest);
}
```

**Détails :**
- **ConnectionFactory** : Crée les connexions JMS
- **Connection** : Connexion au broker ActiveMQ
- **Session** : Contexte pour créer messages/producers
- **Topic** : "board.actions" - tous les abonnés reçoivent
- **Producer** : Envoie les messages sur le topic

#### 4.3 Gestion des Clients

```java
public void start() throws IOException {
    ServerSocket ss = new ServerSocket(5000);
    System.out.println("TCP server listening on 5000");
    while(true) {
        Socket s = ss.accept();
        ClientHandler ch = new ClientHandler(s);
        clients.add(ch);
        pool.submit(ch);
    }
}
```

**Mécanisme :**
- **ServerSocket** : Écoute sur le port 5000
- **accept()** : Bloque jusqu'à une nouvelle connexion
- **ClientHandler** : Thread gérant un client
- **ConcurrentHashMap.newKeySet()** : Thread-safe pour les clients
- **ExecutorService** : Pool de 50 threads pour gérer les clients

#### 4.4 ClientHandler - Gestion d'un Client

```java
private class ClientHandler implements Runnable {
    private Socket socket;
    private BufferedReader in;
    private BufferedWriter out;
    
    @Override
    public void run() {
        String line;
        try {
            while((line = in.readLine()) != null) {
                // Parse action JSON
                Action a = mapper.readValue(line, Action.class);
                
                // Broadcast à tous les clients
                broadcast(line);
                
                // Publier sur JMS
                TextMessage msg = jmsSession.createTextMessage(line);
                producer.send(msg);
            }
        } catch(Exception e) { 
            e.printStackTrace(); 
        }
    }
}
```

**Flux de Traitement :**
1. **Réception** : Lit une ligne JSON du client
2. **Parsing** : Convertit JSON → Action avec Jackson
3. **Broadcast** : Envoie à tous les clients connectés
4. **JMS** : Publie sur le topic pour persistance

#### 4.5 Broadcast

```java
private void broadcast(String msg) {
    clients.forEach(client -> client.send(msg));
}

public synchronized void send(String msg) {
    try { 
        out.write(msg); 
        out.write("\n"); 
        out.flush(); 
    } catch(IOException e) { 
        e.printStackTrace();
    }
}
```

**Caractéristiques :**
- **Broadcast** : Envoie à tous les clients sauf l'émetteur
- **Synchronized** : Thread-safe pour l'écriture
- **Flush** : Force l'envoi immédiat

### 🔒 Gestion de la Concurrence

- **Set<ClientHandler>** : Thread-safe avec ConcurrentHashMap
- **ExecutorService** : Pool de threads pour clients
- **Synchronized send()** : Protection de l'écriture

### 📊 Métriques

- **Port** : 5000
- **Threads max** : 50 clients simultanés
- **Protocole** : TCP (fiable, ordonné)
- **Format** : JSON (ligne par ligne)

---

## 5. Module Client-JavaFX - Interface Graphique Java

### 📍 Localisation
```
client-javafx/
└── src/main/java/com/smartcollab/client/
    ├── MainApp.java
    └── CanvasView.java
```

### 🎯 Rôle

Le **client JavaFX** fournit une interface graphique complète pour :
- ✅ Dessiner sur un canvas interactif
- ✅ Se connecter au serveur TCP
- ✅ Envoyer/recevoir des actions en temps réel
- ✅ Gérer les couleurs, épaisseur, mode eraser

### 🎨 Interface Utilisateur

#### 5.1 Structure de l'Interface

```
┌─────────────────────────────────────────────────┐
│  Toolbar                                         │
│  [Clear] [Draw] [Eraser] [Colors] [Thickness]   │
├─────────────────────────────────────────────────┤
│                                                  │
│              Canvas (800x600)                    │
│                                                  │
│                                                  │
└─────────────────────────────────────────────────┘
```

#### 5.2 Composants de la Toolbar

**1. Bouton Clear**
- Efface tout le canvas
- Envoie une action CLEAR au serveur

**2. Boutons Draw/Eraser**
- **Draw** (vert) : Mode dessin normal
- **Eraser** (rouge) : Mode effacement (dessine en blanc)

**3. Sélection de Couleur**
- 8 boutons de couleur prédéfinis
- Black, Red, Blue, Green, Yellow, Purple, Orange, Pink

**4. Slider d'Épaisseur**
- Range : 1 à 20 pixels
- Affichage en temps réel de la valeur

### 📝 Fonctionnement Détaillé

#### 5.3 Connexion au Serveur

```java
public void startNetworking() {
    try {
        tcpSocket = new Socket("localhost", 5000);
        writer = new BufferedWriter(
            new OutputStreamWriter(tcpSocket.getOutputStream()));
        reader = new BufferedReader(
            new InputStreamReader(tcpSocket.getInputStream()));
        
        // Thread d'écoute
        new Thread(this::listen).start();
        
        // UDP cursor sender
        cursorSender = new UDPCursorSender(user);
        cursorSender.start();
    } catch (IOException e) {
        e.printStackTrace();
    }
}
```

**Étapes :**
1. Création Socket TCP vers localhost:5000
2. Création des streams (writer/reader)
3. Démarrage thread d'écoute
4. Initialisation UDP pour curseur

#### 5.4 Gestion du Dessin

```java
canvas.addEventHandler(MouseEvent.MOUSE_PRESSED, e -> {
    isDrawing = true;
    currentStroke = new ArrayList<>();
    currentStroke.add(new Point(e.getX(), e.getY()));
    // Dessine le point initial
});

canvas.addEventHandler(MouseEvent.MOUSE_DRAGGED, e -> {
    if (isDrawing) {
        currentStroke.add(new Point(e.getX(), e.getY()));
        // Dessine la ligne
        graphics.lineTo(e.getX(), e.getY());
        graphics.stroke();
    }
});

canvas.addEventHandler(MouseEvent.MOUSE_RELEASED, e -> {
    if (isDrawing && !currentStroke.isEmpty()) {
        sendDraw(currentStroke);  // Envoie au serveur
        isDrawing = false;
    }
});
```

**Flux :**
1. **MOUSE_PRESSED** : Début du trait, collecte premier point
2. **MOUSE_DRAGGED** : Ajoute points, dessine localement
3. **MOUSE_RELEASED** : Fin du trait, envoie au serveur

#### 5.5 Envoi d'Action

```java
private void sendDraw(List<Point> stroke) {
    Action action = new Action();
    action.type = "erase".equals(drawMode) ? "ERASE" : "DRAW";
    action.user = user;
    action.stroke = stroke;
    action.color = "erase".equals(drawMode) ? "white" : currentColor;
    action.thickness = currentThickness;
    action.timestamp = System.currentTimeMillis();
    sendAction(action);
}

private void sendAction(Action action) {
    try {
        String payload = mapper.writeValueAsString(action);
        writer.write(payload);
        writer.write("\n");
        writer.flush();
    } catch (IOException e) {
        e.printStackTrace();
    }
}
```

**Processus :**
1. Création Action avec tous les points
2. Sérialisation JSON avec Jackson
3. Envoi via TCP (ligne par ligne)

#### 5.6 Réception d'Action

```java
private void listen() {
    String line;
    try {
        while ((line = reader.readLine()) != null) {
            Action action = mapper.readValue(line, Action.class);
            
            // Ignore ses propres actions
            if (user.equals(action.user)) {
                continue;
            }
            
            if ("CLEAR".equalsIgnoreCase(action.type)) {
                Platform.runLater(() -> 
                    graphics.clearRect(0, 0, 
                        canvas.getWidth(), canvas.getHeight()));
            } else if ("DRAW".equalsIgnoreCase(action.type) || 
                       "ERASE".equalsIgnoreCase(action.type)) {
                Platform.runLater(() -> 
                    drawStroke(action.stroke, 
                        action.color, action.thickness));
            }
        }
    } catch (IOException e) {
        e.printStackTrace();
    }
}
```

**Points Importants :**
- **Platform.runLater()** : Exécute sur le thread JavaFX (obligatoire)
- **Ignore own actions** : Évite les doublons (déjà dessiné localement)
- **Thread séparé** : Ne bloque pas l'interface

#### 5.7 Dessin d'un Trait Reçu

```java
private void drawStroke(List<Point> stroke, String colorStr, int thickness) {
    Color color = Color.web(colorStr);
    graphics.setStroke(color);
    graphics.setLineWidth(thickness);
    
    // Premier point
    Point first = stroke.get(0);
    graphics.fillOval(first.x - 2, first.y - 2, 4, 4);
    
    // Lignes entre points
    graphics.beginPath();
    graphics.moveTo(first.x, first.y);
    for (int i = 1; i < stroke.size(); i++) {
        Point curr = stroke.get(i);
        graphics.lineTo(curr.x, curr.y);
    }
    graphics.stroke();
}
```

### 🎨 Fonctionnalités Avancées

- **Couleurs personnalisées** : Support hex et noms
- **Épaisseur variable** : 1-20 pixels
- **Mode Eraser** : Dessine en blanc pour effacer
- **Synchronisation temps réel** : Latence minimale

---

## 6. Module Client-Python - Interface Graphique Python

### 📍 Localisation
```
client-python/
├── main.py
├── canvas_view.py
└── udp_cursor_sender.py
```

### 🎯 Rôle

Le **client Python** est une alternative au client JavaFX, offrant :
- ✅ Mêmes fonctionnalités que le client Java
- ✅ Plus léger (pas besoin de JavaFX)
- ✅ Démonstration d'interopérabilité

### 🐍 Architecture Python

#### 6.1 Structure

```
main.py
  └── CanvasView (tkinter.Frame)
      ├── Toolbar (couleurs, épaisseur, modes)
      ├── Canvas (tkinter.Canvas)
      ├── TCP Client (socket)
      └── UDP Cursor Sender
```

#### 6.2 Interface Tkinter

```python
class CanvasView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        # Toolbar avec tous les contrôles
        toolbar = tk.Frame(self)
        # Canvas avec scrollbars
        canvas_frame = tk.Frame(self)
        self.canvas = tk.Canvas(canvas_frame, 
                                width=1200, height=800,
                                scrollregion=(0, 0, 2000, 2000))
```

**Avantages Tkinter :**
- Inclus avec Python (pas de dépendances)
- Simple et efficace
- Multi-plateforme

#### 6.3 Connexion TCP

```python
def start_networking(self):
    self.tcp_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    self.tcp_socket.connect(("localhost", 5000))
    self.tcp_writer = self.tcp_socket.makefile('w', encoding='utf-8')
    self.tcp_reader = self.tcp_socket.makefile('r', encoding='utf-8')
    
    # Thread d'écoute
    listen_thread = threading.Thread(target=self.listen, daemon=True)
    listen_thread.start()
```

**Différences avec Java :**
- `makefile()` : Crée des streams texte
- `daemon=True` : Thread se termine avec le programme
- Même protocole JSON que Java

#### 6.4 Gestion des Événements

```python
def on_mouse_press(self, event):
    self.is_drawing = True
    self.current_stroke = [{"x": event.x, "y": event.y}]
    # Dessine le point initial

def on_mouse_drag(self, event):
    if self.is_drawing:
        self.current_stroke.append({"x": event.x, "y": event.y})
        # Dessine la ligne
        self.canvas.create_line(self.last_x, self.last_y, 
                               event.x, event.y,
                               fill=self.current_color, 
                               width=self.current_thickness)

def on_mouse_release(self, event):
    if self.is_drawing and len(self.current_stroke) > 0:
        self.send_draw(self.current_stroke)
```

**Points Clés :**
- Dictionnaires Python au lieu d'objets Point
- `canvas.after()` : Équivalent de Platform.runLater()
- Même logique que le client Java

### 🔄 Interopérabilité

**Compatibilité :**
- ✅ Même format JSON
- ✅ Même protocole TCP
- ✅ Même structure Action
- ✅ Clients Java et Python peuvent collaborer

---

## 7. Module Cursor-Service - Service UDP

### 📍 Localisation
```
cursor-service/
└── src/main/java/com/smartcollab/cursor/
    ├── CursorUdpServer.java
    └── UDPCursorSender.java
```

### 🎯 Rôle

Le **service UDP** gère les positions de curseur en temps réel :
- ✅ Envoi fréquent des positions (UDP léger)
- ✅ Broadcast aux autres clients
- ✅ Normalisation des coordonnées (0.0-1.0)

### 📡 Pourquoi UDP ?

**Avantages UDP pour les curseurs :**
- ✅ **Léger** : Pas de connexion à maintenir
- ✅ **Rapide** : Pas de garantie de livraison nécessaire
- ✅ **Fréquent** : Envoi à chaque mouvement (moins de overhead)
- ✅ **Non-critique** : Perdre quelques positions n'est pas grave

**vs TCP :**
- TCP : Fiable mais plus lourd pour données fréquentes
- UDP : Léger mais peut perdre des paquets

### 📝 Fonctionnement

#### 7.1 UDPCursorSender (Client)

```java
public class UDPCursorSender {
    private DatagramSocket socket;
    private InetAddress addr;
    private int port = 6000;
    private String user;
    private ObjectMapper mapper;
    
    public void send(double normalizedX, double normalizedY) {
        Cursor c = new Cursor(user, normalizedX, normalizedY);
        byte[] b = mapper.writeValueAsString(c).getBytes(StandardCharsets.UTF_8);
        DatagramPacket p = new DatagramPacket(b, b.length, addr, port);
        socket.send(p);
    }
}
```

**Processus :**
1. Crée un Cursor avec position normalisée
2. Sérialise en JSON
3. Crée DatagramPacket
4. Envoie via UDP

#### 7.2 CursorUdpServer

```java
public class CursorUdpServer {
    private int port = 6000;
    private DatagramSocket socket;
    private ObjectMapper mapper;
    
    public void start() throws Exception {
        socket = new DatagramSocket(port);
        byte[] buf = new byte[1024];
        
        while(true) {
            DatagramPacket p = new DatagramPacket(buf, buf.length);
            socket.receive(p);
            
            String json = new String(p.getData(), 0, p.getLength(), 
                                   StandardCharsets.UTF_8);
            Cursor c = mapper.readValue(json, Cursor.class);
            
            // Log ou broadcast aux clients
            System.out.println("Cursor: " + c.user + 
                             " x=" + c.x + " y=" + c.y);
        }
    }
}
```

**Fonctionnement :**
1. Écoute sur port 6000
2. Reçoit DatagramPacket
3. Parse JSON → Cursor
4. Log ou broadcast

### 📊 Caractéristiques

- **Port** : 6000
- **Format** : JSON (Cursor)
- **Fréquence** : À chaque mouvement de souris
- **Normalisation** : 0.0 à 1.0 (adaptable)

---

## 8. Module RMI-Services - Authentification RMI

### 📍 Localisation
```
rmi-services/
└── src/main/java/com/smartcollab/rmi/
    ├── AuthService.java (Interface)
    ├── AuthServiceImpl.java (Implémentation)
    └── AuthServerLauncher.java
```

### 🎯 Rôle

Le **service RMI** fournit l'authentification distante :
- ✅ Login/Logout des utilisateurs
- ✅ Gestion des sessions
- ✅ Appels de méthodes distantes

### 🔧 Architecture RMI

```
┌─────────────────────────────────────┐
│      RMI Registry (Port 1099)      │
│  ┌──────────────────────────────┐  │
│  │   AuthService (Remote)        │  │
│  │   - login(user, pass)         │  │
│  │   - logout(user)              │  │
│  └──────────────────────────────┘  │
└─────────────────────────────────────┘
           ▲
           │ RMI Call
           │
    ┌──────┴──────┐
    │   Client    │
    └─────────────┘
```

### 📝 Fonctionnement Détaillé

#### 8.1 Interface Remote

```java
public interface AuthService extends Remote {
    boolean login(String user, String pass) throws RemoteException;
    void logout(String user) throws RemoteException;
}
```

**Caractéristiques :**
- Étend `Remote` (marqueur RMI)
- Méthodes lancent `RemoteException`
- Interface partagée client/serveur

#### 8.2 Implémentation

```java
public class AuthServiceImpl extends UnicastRemoteObject 
                             implements AuthService {
    private ConcurrentHashMap<String, Boolean> sessions;
    
    protected AuthServiceImpl() throws RemoteException {
        super();
        sessions = new ConcurrentHashMap<>();
    }
    
    @Override
    public boolean login(String user, String pass) throws RemoteException {
        if (user == null || user.isEmpty()) {
            return false;
        }
        sessions.put(user, true);
        System.out.println("User logged in: " + user);
        return true;
    }
    
    @Override
    public void logout(String user) throws RemoteException {
        sessions.remove(user);
        System.out.println("User logged out: " + user);
    }
}
```

**Points Importants :**
- `UnicastRemoteObject` : Exporte l'objet pour RMI
- `ConcurrentHashMap` : Thread-safe pour sessions
- **Demo** : Accepte tout utilisateur non-vide

#### 8.3 Lancement du Serveur

```java
public class AuthServerLauncher {
    public static void main(String[] args) throws Exception {
        // Créer le registry
        LocateRegistry.createRegistry(1099);
        
        // Créer l'implémentation
        AuthServiceImpl impl = new AuthServiceImpl();
        
        // Obtenir le registry
        Registry reg = LocateRegistry.getRegistry();
        
        // Bind le service
        reg.rebind("AuthService", impl);
        
        System.out.println("RMI AuthService bound");
    }
}
```

**Étapes :**
1. Créer le registry sur port 1099
2. Créer l'implémentation
3. Obtenir référence au registry
4. Bind avec nom "AuthService"

#### 8.4 Utilisation Client (Exemple)

```java
// Obtenir le registry
Registry registry = LocateRegistry.getRegistry("localhost", 1099);

// Lookup le service
AuthService authService = (AuthService) registry.lookup("AuthService");

// Appel distant
boolean loggedIn = authService.login("user123", "password");
```

### 🔒 Sécurité RMI

**Dans un environnement réel :**
- ✅ Authentification forte (hash passwords)
- ✅ Chiffrement des communications
- ✅ Gestion des permissions
- ✅ Timeout des sessions

### 📊 Caractéristiques

- **Port** : 1099 (RMI Registry standard)
- **Protocole** : RMI (Java Remote Method Invocation)
- **Sessions** : Stockées en mémoire (ConcurrentHashMap)

---

## 9. Module JMS-Workers - Consommateur JMS

### 📍 Localisation
```
jms-workers/
└── src/main/java/com/smartcollab/jms/
    └── JmsConsumerWorker.java
```

### 🎯 Rôle

Le **worker JMS** consomme les messages du topic :
- ✅ Écoute le topic "board.actions"
- ✅ Log toutes les actions
- ✅ Prêt pour persistance (DB/fichier)

### 📡 Architecture JMS

```
┌─────────────────────────────────────┐
│        ActiveMQ Broker              │
│         (Port 61616)                │
│  ┌──────────────────────────────┐  │
│  │   Topic: board.actions        │  │
│  └──────────────────────────────┘  │
└─────────────────────────────────────┘
           ▲              ▲
           │              │
    ┌──────┴──────┐  ┌────┴──────┐
    │  Producer   │  │ Consumer  │
    │ (TcpServer) │  │  (Worker) │
    └─────────────┘  └───────────┘
```

### 📝 Fonctionnement

#### 9.1 Connexion JMS

```java
public static void main(String[] args) throws Exception {
    ActiveMQConnectionFactory factory = 
        new ActiveMQConnectionFactory("tcp://localhost:61616");
    Connection con = factory.createConnection();
    con.start();
    
    Session s = con.createSession(false, Session.AUTO_ACKNOWLEDGE);
    Destination dest = s.createTopic("board.actions");
    MessageConsumer consumer = s.createConsumer(dest);
```

**Composants :**
- **ConnectionFactory** : Crée les connexions
- **Connection** : Connexion au broker
- **Session** : Contexte pour messages
- **Topic** : "board.actions" (pub/sub)
- **Consumer** : Reçoit les messages

#### 9.2 MessageListener

```java
consumer.setMessageListener(m -> {
    if (m instanceof TextMessage) {
        try {
            String txt = ((TextMessage) m).getText();
            System.out.println("JMS received: " + txt);
            
            // TODO: Persist to DB or file
            // Example:
            // Action action = mapper.readValue(txt, Action.class);
            // actionRepository.save(action);
            
        } catch (JMSException e) {
            e.printStackTrace();
        }
    }
});
```

**Fonctionnement :**
- **MessageListener** : Callback asynchrone
- **TextMessage** : Message texte (JSON)
- **Asynchrone** : Non-bloquant

### 🎯 Modèle Pub/Sub

**Topic vs Queue :**
- **Topic** : Tous les abonnés reçoivent (broadcast)
- **Queue** : Un seul consommateur reçoit (load balancing)

**Pourquoi Topic ici ?**
- Plusieurs workers peuvent écouter
- Historique possible
- Découplage producteur/consommateur

### 💾 Persistance Future

**Exemples d'implémentation :**

```java
// Option 1: Base de données
@Autowired
ActionRepository repository;

public void persist(Action action) {
    repository.save(action);
}

// Option 2: Fichier
public void persistToFile(Action action) {
    try (FileWriter fw = new FileWriter("actions.log", true)) {
        fw.write(mapper.writeValueAsString(action) + "\n");
    }
}

// Option 3: Replay
public void replayActions() {
    List<Action> history = repository.findAll();
    for (Action action : history) {
        // Rejouer l'action
    }
}
```

### 📊 Caractéristiques

- **Broker** : ActiveMQ (port 61616)
- **Topic** : "board.actions"
- **Mode** : Pub/Sub (Topic)
- **Acknowledgment** : AUTO_ACKNOWLEDGE

---

## 10. Module CORBA-Modules - Reconnaissance de Formes

### 📍 Localisation
```
corba-modules/
└── idl/
    └── ShapeRecognizer.idl
```

### 🎯 Rôle

Le **module CORBA** définit une interface pour la reconnaissance de formes :
- ✅ Interface IDL (Interface Definition Language)
- ✅ Reconnaissance de formes à partir de points
- ✅ Interopérabilité multi-langages

### 🔧 Architecture CORBA

```
┌─────────────────────────────────────┐
│      CORBA ORB (Object Request     │
│           Broker)                  │
│  ┌──────────────────────────────┐  │
│  │  ShapeRecognizer (IDL)       │  │
│  │  - recognize(PointSeq)       │  │
│  └──────────────────────────────┘  │
└─────────────────────────────────────┘
           ▲
           │ IIOP
           │
    ┌──────┴──────┐
    │   Client    │
    │ (Java/C++/  │
    │  Python)    │
    └─────────────┘
```

### 📝 Interface IDL

```idl
module SmartCollab {
    struct Point {
        double x;
        double y;
    };
    
    typedef sequence<Point> PointSeq;
    
    struct Shape {
        string type;      // "circle", "rectangle", etc.
        double cx;        // Centre X
        double cy;        // Centre Y
        double r;         // Rayon (pour cercle)
    };
    
    interface ShapeRecognizer {
        Shape recognize(in PointSeq stroke);
    };
};
```

**Éléments IDL :**
- **module** : Namespace
- **struct** : Structure de données
- **sequence** : Tableau dynamique
- **interface** : Interface distante
- **in** : Paramètre d'entrée

### 🔄 Processus CORBA

#### 1. Compilation IDL

```bash
# Générer les stubs avec JacORB
idlj -fall ShapeRecognizer.idl
```

**Génère :**
- Stubs client
- Skeletons serveur
- Helpers (sérialisation)

#### 2. Implémentation Serveur

```java
public class ShapeRecognizerImpl extends ShapeRecognizerPOA {
    @Override
    public Shape recognize(PointSeq stroke) {
        // Algorithme de reconnaissance
        // Exemple simple : cercle médian
        double cx = 0, cy = 0;
        for (Point p : stroke) {
            cx += p.x;
            cy += p.y;
        }
        cx /= stroke.length;
        cy /= stroke.length;
        
        // Calculer rayon moyen
        double r = 0;
        for (Point p : stroke) {
            double dist = Math.sqrt(
                Math.pow(p.x - cx, 2) + Math.pow(p.y - cy, 2));
            r += dist;
        }
        r /= stroke.length;
        
        Shape shape = new Shape();
        shape.type = "circle";
        shape.cx = cx;
        shape.cy = cy;
        shape.r = r;
        return shape;
    }
}
```

#### 3. Client CORBA

```java
// Initialiser ORB
ORB orb = ORB.init(args, null);

// Résoudre NameService
org.omg.CORBA.Object objRef = 
    orb.resolve_initial_references("NameService");
NamingContextExt ncRef = NamingContextExtHelper.narrow(objRef);

// Résoudre ShapeRecognizer
NameComponent path[] = ncRef.to_name("ShapeRecognizer");
ShapeRecognizer recognizer = 
    ShapeRecognizerHelper.narrow(ncRef.resolve(path));

// Appel distant
PointSeq points = new PointSeq();
// ... ajouter points ...
Shape shape = recognizer.recognize(points);
```

### 🌐 Interopérabilité

**CORBA permet :**
- ✅ Client Java → Serveur C++
- ✅ Client Python → Serveur Java
- ✅ Client C++ → Serveur Java
- ✅ Multi-langages via IIOP

### 📊 Caractéristiques

- **ORB** : JacORB (Java)
- **Protocole** : IIOP (Internet Inter-ORB Protocol)
- **Langage** : IDL (Interface Definition Language)
- **Interopérabilité** : Multi-langages

---

## 11. Flux de Communication

### 🔄 Vue d'Ensemble

```
┌──────────┐                    ┌──────────┐
│ Client 1 │                    │ Client 2 │
└────┬─────┘                    └────┬─────┘
     │                               │
     │  TCP (Actions)                │
     │  UDP (Curseur)                │
     │                               │
     └───────────┬───────────────────┘
                 │
        ┌────────▼────────┐
        │  TCP Server     │
        │  (Port 5000)    │
        └────────┬────────┘
                 │
        ┌────────┼────────┐
        │        │        │
    ┌───▼───┐ ┌─▼──┐ ┌───▼───┐
    │  JMS  │ │UDP │ │  RMI  │
    │Topic  │ │6000│ │ 1099  │
    └───────┘ └────┘ └───────┘
```

### 📡 Flux Détaillé : Action de Dessin

#### Étape 1 : Client Dessine
```
Client → Mouse Drag → Collecte Points → Mouse Release
```

#### Étape 2 : Envoi au Serveur
```
Client → TCP Socket → JSON Action → TcpServer
```

#### Étape 3 : Traitement Serveur
```
TcpServer → Parse JSON → Broadcast → JMS Publish
```

#### Étape 4 : Réception Clients
```
TcpServer → Broadcast → Tous les Clients → Affichage
```

#### Étape 5 : Persistance (Optionnel)
```
JMS Topic → JmsConsumerWorker → Log/Persist
```

### 🔀 Séquence Complète

```
1. Client 1 dessine
   ↓
2. Client 1 envoie Action (TCP)
   ↓
3. TcpServer reçoit Action
   ↓
4. TcpServer broadcast à tous (sauf Client 1)
   ↓
5. TcpServer publie sur JMS
   ↓
6. Client 2 reçoit Action
   ↓
7. Client 2 affiche le dessin
   ↓
8. JmsConsumerWorker reçoit (pour log)
```

### 📊 Protocoles par Fonctionnalité

| Fonctionnalité | Protocole | Port | Raison |
|----------------|-----------|------|--------|
| Actions dessin | TCP | 5000 | Fiable, ordonné |
| Positions curseur | UDP | 6000 | Léger, fréquent |
| Authentification | RMI | 1099 | Appels méthodes |
| Persistance | JMS | 61616 | Découplage |
| Reconnaissance | CORBA | Variable | Interopérabilité |

---

## 12. Démonstration Pratique

### 🎬 Scénario de Démo

#### Phase 1 : Démarrage (2 min)
1. Démarrer ActiveMQ
2. Démarrer TcpServer
3. Vérifier les logs

#### Phase 2 : Clients (3 min)
1. Lancer Client 1 (Python)
2. Lancer Client 2 (JavaFX)
3. Vérifier connexions

#### Phase 3 : Collaboration (5 min)
1. Dessiner dans Client 1
2. Observer dans Client 2
3. Tester couleurs, épaisseur
4. Tester eraser
5. Tester clear

#### Phase 4 : Multi-Clients (3 min)
1. Lancer Client 3
2. Tous dessinent simultanément
3. Observer synchronisation

#### Phase 5 : Services (2 min)
1. Montrer logs JMS
2. Montrer serveur UDP
3. Expliquer architecture

### 📹 Points à Démontrer

✅ **Temps réel** : Latence minimale
✅ **Synchronisation** : Tous voient les mêmes actions
✅ **Multi-protocoles** : TCP, UDP, JMS, RMI
✅ **Interopérabilité** : Java et Python
✅ **Robustesse** : Gestion multi-clients

---

## 13. Conclusion et Perspectives

### ✅ Réalisations

- ✅ Architecture modulaire Maven
- ✅ Multi-protocoles (TCP, UDP, RMI, JMS, CORBA)
- ✅ Collaboration temps réel
- ✅ Clients multi-langages (Java/Python)
- ✅ Interface riche (couleurs, épaisseur, eraser)

### 🚀 Améliorations Futures

#### Court Terme
- [ ] Persistance base de données
- [ ] Replay des actions
- [ ] Gestion déconnexions
- [ ] Chat textuel

#### Moyen Terme
- [ ] Reconnaissance formes (CORBA)
- [ ] Sauvegarde/Chargement
- [ ] Export PNG/PDF
- [ ] Formes prédéfinies

#### Long Terme
- [ ] Authentification forte (RMI)
- [ ] Chiffrement
- [ ] Serveur distribué
- [ ] Mobile app

### 📚 Apprentissages

- ✅ Architecture distribuée
- ✅ Protocoles réseau
- ✅ Synchronisation temps réel
- ✅ Interopérabilité
- ✅ Design modulaire

### 🎓 Conclusion

**SmartCollab** démontre avec succès :
- L'utilisation de multiples protocoles de communication
- L'architecture modulaire et extensible
- La collaboration en temps réel
- L'interopérabilité entre langages

**Le projet est prêt pour des améliorations futures et peut servir de base pour des applications collaboratives plus complexes.**

---

## 📞 Support et Documentation

- **README.md** : Documentation complète
- **QUICK_START.md** : Démarrage rapide
- **DEMO_SCRIPT.md** : Script de démonstration

---

**Fin de la Présentation**

*SmartCollab - Application de Dessin Collaboratif en Temps Réel*

