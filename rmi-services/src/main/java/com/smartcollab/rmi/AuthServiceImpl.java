package com.smartcollab.rmi;

import java.rmi.RemoteException;
import java.rmi.server.UnicastRemoteObject;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Implémentation du service d'authentification RMI
 * Gère l'inscription, la connexion et les sessions utilisateurs
 */
public class AuthServiceImpl extends UnicastRemoteObject implements AuthService {

    // Stockage des utilisateurs (username -> User)
    private final ConcurrentHashMap<String, User> users = new ConcurrentHashMap<>();
    
    // Sessions actives (token -> username)
    private final ConcurrentHashMap<String, String> sessions = new ConcurrentHashMap<>();
    
    // Username -> token (pour retrouver rapidement)
    private final ConcurrentHashMap<String, String> userTokens = new ConcurrentHashMap<>();

    protected AuthServiceImpl() throws RemoteException {
        super();
        // Créer quelques utilisateurs de démo
        initializeDemoUsers();
    }

    /**
     * Initialise quelques utilisateurs de démonstration
     */
    private void initializeDemoUsers() {
        try {
            register("admin", "admin123");
            register("user1", "password1");
            register("user2", "password2");
            System.out.println("[AUTH] Initialized demo users: admin/admin123, user1/password1, user2/password2");
        } catch (RemoteException e) {
            System.err.println("Error initializing demo users: " + e.getMessage());
        }
    }

    @Override
    public boolean register(String username, String password) throws RemoteException {
        if (username == null || username.isEmpty() || password == null || password.isEmpty()) {
            System.out.println("[AUTH] Registration failed: Invalid username or password");
            return false;
        }
        
        // Vérifier si l'utilisateur existe déjà
        if (users.containsKey(username)) {
            System.out.println("[AUTH] Registration failed: User '" + username + "' already exists");
            return false;
        }
        
        // Hasher le mot de passe
        String hashedPassword = PasswordHasher.hashPassword(password);
        
        // Créer et stocker l'utilisateur
        User user = new User(username, hashedPassword);
        users.put(username, user);
        
        System.out.println("[AUTH] User registered: " + username);
        return true;
    }

    @Override
    public String login(String username, String password) throws RemoteException {
        if (username == null || username.isEmpty() || password == null || password.isEmpty()) {
            System.out.println("[AUTH] Login failed: Invalid credentials");
            return null;
        }
        
        // Vérifier si l'utilisateur existe
        User user = users.get(username);
        if (user == null) {
            System.out.println("[AUTH] Login failed: User '" + username + "' not found");
            return null;
        }
        
        // Vérifier si l'utilisateur est déjà connecté
        if (userTokens.containsKey(username)) {
            String existingToken = userTokens.get(username);
            if (sessions.containsKey(existingToken)) {
                System.out.println("[AUTH] Login failed: User '" + username + "' already logged in");
                return null;
            }
        }
        
        // Vérifier le mot de passe
        if (!PasswordHasher.verifyPassword(password, user.getHashedPassword())) {
            System.out.println("[AUTH] Login failed: Invalid password for user '" + username + "'");
            return null;
        }
        
        // Créer un token de session
        String sessionToken = UUID.randomUUID().toString();
        
        // Stocker la session
        sessions.put(sessionToken, username);
        userTokens.put(username, sessionToken);
        
        System.out.println("[AUTH] User logged in: " + username + " (token: " + sessionToken.substring(0, 8) + "...)");
        return sessionToken;
    }

    @Override
    public void logout(String sessionToken) throws RemoteException {
        if (sessionToken == null || sessionToken.isEmpty()) {
            return;
        }
        
        String username = sessions.remove(sessionToken);
        if (username != null) {
            userTokens.remove(username);
            System.out.println("[AUTH] User logged out: " + username);
        } else {
            System.out.println("[AUTH] Logout failed: Invalid session token");
        }
    }

    @Override
    public String validateSession(String sessionToken) throws RemoteException {
        if (sessionToken == null || sessionToken.isEmpty()) {
            return null;
        }
        
        return sessions.get(sessionToken);
    }

    @Override
    public boolean isLoggedIn(String username) throws RemoteException {
        if (username == null || username.isEmpty()) {
            return false;
        }
        
        String token = userTokens.get(username);
        return token != null && sessions.containsKey(token);
    }
    
    /**
     * Méthode utilitaire pour obtenir le nombre d'utilisateurs enregistrés
     * @return Nombre d'utilisateurs
     */
    public int getUserCount() {
        return users.size();
    }
    
    /**
     * Méthode utilitaire pour obtenir le nombre de sessions actives
     * @return Nombre de sessions actives
     */
    public int getActiveSessionCount() {
        return sessions.size();
    }
}

