# Script de Démonstration SmartCollab

## 🎬 Scénario de Démonstration Complète

### Étape 1 : Préparation (2 minutes)

**Narrateur** : "Bonjour, je vais vous présenter SmartCollab, une application de dessin collaboratif en temps réel utilisant plusieurs protocoles de communication."

**Actions** :
1. Ouvrir le terminal/IntelliJ
2. Montrer la structure du projet
3. Expliquer l'architecture multi-modules

**Points à mentionner** :
- "Le projet utilise Maven avec 7 modules"
- "Chaque module a une responsabilité spécifique"
- "Nous utilisons TCP, UDP, RMI, JMS et CORBA"

---

### Étape 2 : Démarrage des Services (3 minutes)

**Narrateur** : "Commençons par démarrer les services nécessaires."

#### 2.1 ActiveMQ (Optionnel)
```bash
cd docker
docker compose up -d
```
**Narrateur** : "ActiveMQ est notre broker JMS. Il permet de publier/s'abonner aux actions de dessin."

#### 2.2 Serveur TCP (OBLIGATOIRE)
**Dans IntelliJ** : Run `TcpServer.main()`

**Narrateur** : 
- "Le serveur TCP écoute sur le port 5000"
- "Il reçoit les actions des clients et les rebroadcast à tous"
- "Il publie aussi sur JMS pour la persistance"

**Vérification** : "TCP server listening on 5000"

#### 2.3 Serveur UDP (Optionnel)
**Dans IntelliJ** : Run `CursorUdpServer.main()`

**Narrateur** : "Le serveur UDP gère les positions de curseur en temps réel."

#### 2.4 JMS Consumer (Optionnel)
**Dans IntelliJ** : Run `JmsConsumerWorker.main()`

**Narrateur** : "Le worker JMS consomme toutes les actions pour les logger ou les persister."

---

### Étape 3 : Démonstration Client (5 minutes)

**Narrateur** : "Maintenant, lançons les clients pour voir la collaboration en action."

#### 3.1 Premier Client (Python)
```bash
cd client-python
python main.py
```

**Narrateur** :
- "Voici l'interface du client Python"
- "Nous avons une barre d'outils avec plusieurs options"
- "Sélection de couleur, épaisseur, mode Draw/Eraser"

**Actions** :
1. Montrer les boutons de couleur
2. Ajuster le slider d'épaisseur
3. Expliquer le mode Draw vs Eraser
4. Montrer le canvas avec scrollbars

#### 3.2 Deuxième Client (JavaFX ou Python)
**Dans IntelliJ** : Run `MainApp.main()`

**Narrateur** : "Lançons un deuxième client pour voir la collaboration."

**Actions** :
1. Dessiner dans le premier client
2. **POINT CLÉ** : "Regardez, le dessin apparaît instantanément dans le deuxième client !"
3. Dessiner dans le deuxième client
4. Montrer la synchronisation bidirectionnelle

---

### Étape 4 : Démonstration des Fonctionnalités (5 minutes)

#### 4.1 Changement de Couleur
**Narrateur** : "Chaque utilisateur peut choisir sa couleur."

**Actions** :
- Client 1 : Dessiner en rouge
- Client 2 : Dessiner en bleu
- **POINT CLÉ** : "Les couleurs sont préservées et synchronisées"

#### 4.2 Épaisseur Variable
**Narrateur** : "L'épaisseur du trait est ajustable de 1 à 20 pixels."

**Actions** :
- Ajuster le slider
- Dessiner avec différentes épaisseurs
- Montrer la synchronisation

#### 4.3 Mode Eraser
**Narrateur** : "Le mode Eraser permet d'effacer en dessinant."

**Actions** :
- Activer Eraser
- Effacer une partie du dessin
- **POINT CLÉ** : "L'effacement est aussi synchronisé !"

#### 4.4 Clear All
**Narrateur** : "Le bouton Clear efface tout le canvas pour tous les utilisateurs."

**Actions** :
- Cliquer Clear dans un client
- **POINT CLÉ** : "Tous les clients se vident simultanément"

---

### Étape 5 : Démonstration Multi-Clients (3 minutes)

**Narrateur** : "Lançons un troisième client pour montrer la collaboration multi-utilisateurs."

**Actions** :
1. Lancer un troisième client
2. Tous les trois dessinent simultanément
3. **POINT CLÉ** : "Chaque action est visible par tous instantanément"

**Narrateur** :
- "Le serveur TCP gère toutes les connexions"
- "Chaque action est broadcastée à tous les clients"
- "C'est du vrai temps réel !"

---

### Étape 6 : Visualisation des Logs (2 minutes)

**Narrateur** : "Regardons ce qui se passe en coulisses."

**Actions** :
1. Montrer les logs du serveur TCP
   - "Voici chaque action reçue"
   - "Le serveur parse le JSON et rebroadcast"
2. Montrer les logs du JMS Consumer
   - "Toutes les actions sont aussi publiées sur JMS"
   - "Cela permet la persistance future"
3. Montrer les logs des clients
   - "[SEND] - Action envoyée"
   - "[RECEIVED] - Action reçue"

---

### Étape 7 : Architecture et Protocoles (3 minutes)

**Narrateur** : "Expliquons l'architecture et les protocoles utilisés."

#### 7.1 TCP (Port 5000)
**Narrateur** :
- "TCP est utilisé pour les actions de dessin"
- "Connexion fiable, garantit la livraison"
- "Le serveur maintient une liste de tous les clients"

#### 7.2 UDP (Port 6000)
**Narrateur** :
- "UDP est utilisé pour les positions de curseur"
- "Plus léger, pas besoin de garantie de livraison"
- "Parfait pour des données fréquentes et non critiques"

#### 7.3 JMS (Port 61616)
**Narrateur** :
- "JMS permet la publication/abonnement"
- "Découplage entre producteurs et consommateurs"
- "Permet la persistance et le replay futur"

#### 7.4 RMI (Port 1099)
**Narrateur** :
- "RMI pour l'authentification"
- "Appels de méthodes distantes"
- "Gestion des sessions utilisateurs"

#### 7.5 CORBA
**Narrateur** :
- "CORBA pour la reconnaissance de formes"
- "Interface IDL définie"
- "Interopérabilité multi-langages"

---

### Étape 8 : Format des Messages (2 minutes)

**Narrateur** : "Regardons le format des messages échangés."

**Actions** :
1. Ouvrir un message JSON dans les logs
2. Expliquer la structure :
   ```json
   {
     "type": "DRAW",
     "user": "user123",
     "stroke": [{"x": 100, "y": 200}, ...],
     "color": "blue",
     "thickness": 3,
     "timestamp": 1234567890
   }
   ```
3. Expliquer chaque champ

---

### Étape 9 : Questions et Conclusion (2 minutes)

**Points à souligner** :
- ✅ Collaboration en temps réel
- ✅ Multi-protocoles (TCP, UDP, RMI, JMS, CORBA)
- ✅ Architecture modulaire Maven
- ✅ Clients multiples (JavaFX et Python)
- ✅ Fonctionnalités avancées (couleurs, épaisseur, eraser)

**Questions possibles** :
- "Comment gérer la déconnexion d'un client ?"
- "Comment persister les actions ?"
- "Comment ajouter plus de fonctionnalités ?"

**Conclusion** :
- "SmartCollab démontre l'utilisation de multiples protocoles de communication"
- "Architecture scalable et modulaire"
- "Prêt pour des améliorations futures"

---

## 🎯 Points Clés à Mettre en Avant

1. **Temps Réel** : Synchronisation instantanée entre clients
2. **Multi-Protocoles** : Utilisation appropriée de chaque protocole
3. **Architecture Modulaire** : Séparation claire des responsabilités
4. **Extensibilité** : Facile d'ajouter de nouvelles fonctionnalités
5. **Interopérabilité** : Clients Java et Python compatibles

---

## ⏱️ Durée Totale : ~25 minutes

- Préparation : 2 min
- Services : 3 min
- Clients : 5 min
- Fonctionnalités : 5 min
- Multi-clients : 3 min
- Logs : 2 min
- Architecture : 3 min
- Messages : 2 min
- Conclusion : 2 min

---

## 📝 Checklist Avant la Démo

- [ ] Tous les services compilent sans erreur
- [ ] ActiveMQ est accessible (si utilisé)
- [ ] Ports 5000, 6000, 61616, 1099 disponibles
- [ ] Au moins 2 clients prêts à lancer
- [ ] Logs visibles dans les consoles
- [ ] Interface fonctionnelle (couleurs, slider, eraser)
- [ ] Connexion réseau stable

---

**Bonne démonstration ! 🚀**

