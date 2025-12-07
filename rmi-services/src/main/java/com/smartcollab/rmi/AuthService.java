package com.smartcollab.rmi;

import java.rmi.Remote;
import java.rmi.RemoteException;

public interface AuthService extends Remote {

    /**
     * Enregistre un nouvel utilisateur
     * @param username Nom d'utilisateur
     * @param password Mot de passe (sera hashé)
     * @return true si l'inscription réussit, false si l'utilisateur existe déjà
     * @throws RemoteException
     */
    boolean register(String username, String password) throws RemoteException;

    /**
     * Authentifie un utilisateur
     * @param username Nom d'utilisateur
     * @param password Mot de passe
     * @return Token de session si succès, null sinon
     * @throws RemoteException
     */
    String login(String username, String password) throws RemoteException;

    /**
     * Déconnecte un utilisateur
     * @param sessionToken Token de session
     * @throws RemoteException
     */
    void logout(String sessionToken) throws RemoteException;

    /**
     * Vérifie si un token de session est valide
     * @param sessionToken Token de session
     * @return Nom d'utilisateur si valide, null sinon
     * @throws RemoteException
     */
    String validateSession(String sessionToken) throws RemoteException;

    /**
     * Vérifie si un utilisateur est connecté
     * @param username Nom d'utilisateur
     * @return true si connecté, false sinon
     * @throws RemoteException
     */
    boolean isLoggedIn(String username) throws RemoteException;
}

