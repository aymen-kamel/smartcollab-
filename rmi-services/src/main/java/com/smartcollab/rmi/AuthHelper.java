package com.smartcollab.rmi;

import java.rmi.NotBoundException;
import java.rmi.RemoteException;
import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;

/**
 * Helper class pour faciliter l'authentification dans les clients
 */
public class AuthHelper {
    
    private static AuthService authService;
    private static String sessionToken;
    private static String username;
    
    /**
     * Initialise la connexion au service d'authentification
     * @param host Adresse du serveur RMI (par défaut: localhost)
     * @param port Port du registry RMI (par défaut: 1099)
     * @return true si la connexion réussit
     */
    public static boolean initialize(String host, int port) {
        try {
            Registry registry = LocateRegistry.getRegistry(host, port);
            authService = (AuthService) registry.lookup("AuthService");
            return true;
        } catch (RemoteException | NotBoundException e) {
            System.err.println("Failed to connect to AuthService: " + e.getMessage());
            return false;
        }
    }
    
    /**
     * Initialise avec localhost:1099
     */
    public static boolean initialize() {
        return initialize("localhost", 1099);
    }
    
    /**
     * Authentifie un utilisateur
     * @param username Nom d'utilisateur
     * @param password Mot de passe
     * @return true si l'authentification réussit
     */
    public static boolean authenticate(String username, String password) {
        if (authService == null) {
            if (!initialize()) {
                return false;
            }
        }
        
        try {
            String token = authService.login(username, password);
            if (token != null) {
                AuthHelper.sessionToken = token;
                AuthHelper.username = username;
                return true;
            }
            return false;
        } catch (RemoteException e) {
            System.err.println("Authentication error: " + e.getMessage());
            return false;
        }
    }
    
    /**
     * Vérifie si l'utilisateur est authentifié
     * @return true si authentifié
     */
    public static boolean isAuthenticated() {
        if (sessionToken == null || authService == null) {
            return false;
        }
        
        try {
            String validatedUsername = authService.validateSession(sessionToken);
            if (validatedUsername != null) {
                return true;
            } else {
                // Session invalide, nettoyer
                sessionToken = null;
                username = null;
                return false;
            }
        } catch (RemoteException e) {
            return false;
        }
    }
    
    /**
     * Déconnecte l'utilisateur actuel
     */
    public static void logout() {
        if (sessionToken != null && authService != null) {
            try {
                authService.logout(sessionToken);
            } catch (RemoteException e) {
                System.err.println("Logout error: " + e.getMessage());
            }
        }
        sessionToken = null;
        username = null;
    }
    
    /**
     * Enregistre un nouvel utilisateur
     * @param username Nom d'utilisateur
     * @param password Mot de passe
     * @return true si l'inscription réussit
     */
    public static boolean register(String username, String password) {
        if (authService == null) {
            if (!initialize()) {
                return false;
            }
        }
        
        try {
            return authService.register(username, password);
        } catch (RemoteException e) {
            System.err.println("Registration error: " + e.getMessage());
            return false;
        }
    }
    
    /**
     * Retourne le token de session actuel
     * @return Token de session ou null
     */
    public static String getSessionToken() {
        return sessionToken;
    }
    
    /**
     * Retourne le nom d'utilisateur actuel
     * @return Nom d'utilisateur ou null
     */
    public static String getUsername() {
        return username;
    }
}

