# 🚀 Guide de Démarrage Rapide - SmartCollab

## ⚡ Démarrage en 3 Étapes

### 1️⃣ Démarrer le Serveur TCP (OBLIGATOIRE)

**Dans IntelliJ IDEA :**
1. Ouvrir `server-core/src/main/java/com/smartcollab/server/TcpServer.java`
2. Clic droit → Run 'TcpServer.main()'
3. Vérifier : Console affiche "TCP server listening on 5000"

**Ou en ligne de commande :**
```bash
cd server-core
mvn exec:java -Dexec.mainClass=com.smartcollab.server.TcpServer
```

---

### 2️⃣ Lancer un Client

#### Option A : Client Python (Recommandé - Plus Simple)
```bash
cd client-python
python main.py
```

#### Option B : Client JavaFX
**Dans IntelliJ :**
1. Ouvrir `client-javafx/src/main/java/com/smartcollab/client/MainApp.java`
2. Clic droit → Run 'MainApp.main()'

---

### 3️⃣ Tester la Collaboration

1. **Lancer un deuxième client** (même méthode)
2. **Dessiner dans le premier client**
3. **Vérifier** : Le dessin apparaît dans le deuxième client ! ✨

---

## 🎨 Fonctionnalités Disponibles

| Fonctionnalité | Comment Utiliser |
|----------------|------------------|
| **Dessiner** | Clic-glisser sur le canvas |
| **Changer couleur** | Cliquer sur un bouton de couleur |
| **Ajuster épaisseur** | Utiliser le slider "Thickness" |
| **Effacer** | Cliquer "Eraser" puis dessiner |
| **Effacer tout** | Cliquer "Clear All" |
| **Défiler** | Utiliser les scrollbars ou molette |

---

## 🔧 Services Optionnels

### ActiveMQ (Pour JMS)
```bash
cd docker
docker compose up -d
```

### Serveur UDP Cursor
**IntelliJ** : Run `CursorUdpServer.main()`

### JMS Consumer
**IntelliJ** : Run `JmsConsumerWorker.main()`

### RMI Auth Server
**IntelliJ** : Run `AuthServerLauncher.main()`

---

## ❓ Problèmes Courants

### "Connection refused"
→ Le serveur TCP n'est pas démarré. Vérifiez l'étape 1.

### "Port already in use"
→ Un autre processus utilise le port. Fermez-le ou changez le port dans le code.

### Les dessins n'apparaissent pas
→ Vérifiez que les deux clients sont connectés (status "Connected")
→ Vérifiez les logs dans la console

### JavaFX ne fonctionne pas
→ Utilisez le client Python à la place
→ Ou ajoutez les VM options JavaFX dans IntelliJ

---

## 📊 Ports Utilisés

| Service | Port | Obligatoire |
|---------|------|-------------|
| TCP Server | 5000 | ✅ OUI |
| UDP Cursor | 6000 | ❌ Non |
| ActiveMQ | 61616 | ❌ Non |
| RMI Registry | 1099 | ❌ Non |

---

## ✅ Checklist Minimum

Pour une démo basique, vous avez besoin de :
- [x] Serveur TCP démarré
- [x] Au moins 2 clients lancés
- [x] Les deux clients affichent "Connected"

C'est tout ! Vous pouvez maintenant collaborer en temps réel ! 🎉

---

**Besoin d'aide ?** Consultez `README.md` pour plus de détails.

