# 🔐 Guide d'Authentification RMI - SmartCollab

## 📋 Vue d'Ensemble

Le module **rmi-services** fournit maintenant une authentification complète avec :
- ✅ Inscription d'utilisateurs
- ✅ Connexion avec vérification des mots de passe (hashés SHA-256)
- ✅ Gestion des sessions avec tokens
- ✅ Déconnexion
- ✅ Validation de session

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│      RMI Registry (Port 1099)          │
│  ┌───────────────────────────────────┐  │
│  │   AuthService (Remote Interface)  │  │
│  │   - register(username, password) │  │
│  │   - login(username, password)     │  │
│  │   - logout(sessionToken)           │  │
│  │   - validateSession(token)         │  │
│  │   - isLoggedIn(username)           │  │
│  └───────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

## 🔧 Composants

### 1. AuthService (Interface)
Définit les méthodes d'authentification disponibles via RMI.

### 2. AuthServiceImpl (Implémentation)
- Gère les utilisateurs (stockage en mémoire)
- Hash les mots de passe avec SHA-256
- Gère les sessions avec tokens UUID
- Thread-safe avec ConcurrentHashMap

### 3. User
Classe représentant un utilisateur avec username et mot de passe hashé.

### 4. PasswordHasher
Utilitaire pour hasher et vérifier les mots de passe.

### 5. AuthHelper
Helper class pour faciliter l'utilisation dans les clients Java.

### 6. AuthClient
Client de test en ligne de commande pour tester l'authentification.

## 🚀 Utilisation

### Étape 1 : Démarrer le Serveur RMI

**Dans IntelliJ :**
1. Ouvrir `rmi-services/src/main/java/com/smartcollab/rmi/AuthServerLauncher.java`
2. Run `AuthServerLauncher.main()`
3. Vérifier : "RMI AuthService bound"

**Utilisateurs de démo créés automatiquement :**
- `admin` / `admin123`
- `user1` / `password1`
- `user2` / `password2`

### Étape 2 : Tester avec AuthClient

**Dans IntelliJ :**
1. Run `AuthClient.main()`
2. Menu interactif :
   ```
   1. Register
   2. Login
   3. Validate Session
   4. Logout
   5. Check Status
   6. Exit
   ```

**Exemple d'utilisation :**
```
Choice: 2
Username: admin
Password: admin123
✓ Login successful!
Session token: a1b2c3d4...
```

### Étape 3 : Utiliser dans les Clients

#### Client JavaFX (À implémenter)

```java
import com.smartcollab.rmi.AuthHelper;

// Initialiser
AuthHelper.initialize("localhost", 1099);

// Authentifier
if (AuthHelper.authenticate("admin", "admin123")) {
    String username = AuthHelper.getUsername();
    String token = AuthHelper.getSessionToken();
    // Continuer avec la connexion TCP
} else {
    // Afficher erreur
}

// Vérifier si toujours authentifié
if (AuthHelper.isAuthenticated()) {
    // Session valide
}

// Déconnexion
AuthHelper.logout();
```

#### Client Python

Le client Python a déjà l'authentification intégrée :
1. Au démarrage, une boîte de dialogue apparaît
2. Entrer username/password
3. Si succès, connexion TCP démarre automatiquement

**Utilisateurs de démo :**
- `admin` / `admin123`
- `user1` / `password1`
- `user2` / `password2`

## 📝 API Détaillée

### register(String username, String password)
```java
boolean success = authService.register("newuser", "password123");
```
- Retourne `true` si l'inscription réussit
- Retourne `false` si l'utilisateur existe déjà
- Hash automatique du mot de passe

### login(String username, String password)
```java
String token = authService.login("admin", "admin123");
```
- Retourne un token de session si succès
- Retourne `null` si échec
- Crée une session active

### logout(String sessionToken)
```java
authService.logout(sessionToken);
```
- Déconnecte l'utilisateur
- Supprime la session

### validateSession(String sessionToken)
```java
String username = authService.validateSession(token);
```
- Retourne le username si token valide
- Retourne `null` si token invalide

### isLoggedIn(String username)
```java
boolean loggedIn = authService.isLoggedIn("admin");
```
- Vérifie si un utilisateur est connecté

## 🔒 Sécurité

### Hash des Mots de Passe
- **Algorithme** : SHA-256
- **Stockage** : Seul le hash est stocké, jamais le mot de passe en clair
- **Vérification** : Hash du mot de passe saisi comparé au hash stocké

### Tokens de Session
- **Format** : UUID (Universally Unique Identifier)
- **Stockage** : En mémoire (ConcurrentHashMap)
- **Validation** : Vérification à chaque requête

### Limitations Actuelles
⚠️ **Pour production :**
- Ajouter expiration des sessions
- Ajouter rate limiting
- Ajouter chiffrement des communications
- Persister les utilisateurs en base de données
- Ajouter salt aux mots de passe

## 🧪 Tests

### Test 1 : Inscription
```
1. Register
Username: testuser
Password: testpass
✓ Registration successful!
```

### Test 2 : Connexion
```
2. Login
Username: testuser
Password: testpass
✓ Login successful!
```

### Test 3 : Connexion Échouée
```
2. Login
Username: testuser
Password: wrongpass
✗ Login failed. Invalid credentials.
```

### Test 4 : Double Connexion
```
2. Login
Username: admin
Password: admin123
✓ Login successful!

2. Login (même utilisateur)
✗ Login failed: User 'admin' already logged in
```

### Test 5 : Validation Session
```
3. Validate Session
✓ Session is valid for user: admin
```

### Test 6 : Déconnexion
```
4. Logout
✓ Logged out successfully.
```

## 🔄 Intégration avec les Clients

### Flux d'Authentification

```
1. Client démarre
   ↓
2. Affiche boîte de dialogue login
   ↓
3. Utilisateur entre credentials
   ↓
4. Appel RMI login()
   ↓
5. Si succès → Token de session
   ↓
6. Connexion TCP au serveur
   ↓
7. Utilisateur peut dessiner
```

### Vérification de Session

Le client peut vérifier périodiquement si la session est toujours valide :

```java
if (!AuthHelper.isAuthenticated()) {
    // Session expirée, demander re-login
    showLoginDialog();
}
```

## 📊 État des Sessions

Le serveur maintient :
- **users** : Map username → User (tous les utilisateurs)
- **sessions** : Map token → username (sessions actives)
- **userTokens** : Map username → token (pour lookup rapide)

## 🐛 Dépannage

### "Connection refused"
→ Le serveur RMI n'est pas démarré
→ Vérifier que `AuthServerLauncher` est en cours d'exécution

### "User already exists"
→ L'utilisateur est déjà enregistré
→ Utiliser `login()` au lieu de `register()`

### "User already logged in"
→ L'utilisateur a déjà une session active
→ Utiliser `logout()` d'abord

### "Invalid credentials"
→ Mauvais username ou password
→ Vérifier les utilisateurs de démo ou s'inscrire

## 📚 Fichiers Créés

- `AuthService.java` - Interface RMI (mise à jour)
- `AuthServiceImpl.java` - Implémentation (améliorée)
- `User.java` - Classe utilisateur
- `PasswordHasher.java` - Utilitaire hash
- `AuthHelper.java` - Helper pour clients Java
- `AuthClient.java` - Client de test CLI
- `auth_helper.py` - Helper pour client Python

## ✅ Fonctionnalités Implémentées

- ✅ Inscription utilisateurs
- ✅ Hash SHA-256 des mots de passe
- ✅ Connexion avec vérification
- ✅ Tokens de session UUID
- ✅ Déconnexion
- ✅ Validation de session
- ✅ Vérification si connecté
- ✅ Gestion multi-sessions
- ✅ Thread-safe
- ✅ Intégration client Python
- ✅ Client de test CLI

## 🚀 Prochaines Étapes

- [ ] Intégrer dans client JavaFX
- [ ] Ajouter expiration des sessions
- [ ] Persister utilisateurs en DB
- [ ] Ajouter salt aux mots de passe
- [ ] Chiffrement des communications
- [ ] Rate limiting
- [ ] Logs d'audit

---

**L'authentification RMI est maintenant complète et fonctionnelle !** 🎉

