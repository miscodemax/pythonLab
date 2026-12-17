# Serveur de messagerie TCP multiclient

Un serveur de chat en temps réel codé de zéro en Python avec la bibliothèque standard (`socket`, `threading`, `datetime`). J'ai réalisé ce projet pour comprendre comment fonctionne une messagerie de groupe (type WhatsApp) sous le capot, sans passer par des frameworks qui masquent la couche réseau.

## Fonctionnement

Le projet repose sur une architecture Client / Serveur en TCP :

```text
  [ Client 1 (Linux) ] ──────┐
                             ▼
  [ Client 2 (Windows) ] ──► [ Serveur TCP (0.0.0.0:8080) ] ──► Broadcast aux autres clients
                             ▲      (1 thread par client)
  [ Client N (...) ] ────────┘
```

* **`server.py`** : Écoute sur toutes les interfaces réseau (`0.0.0.0`) sur le port `8080`, accepte les connexions entrantes et rediffuse chaque message reçu (broadcast) à tous les autres clients connectés.
* **`client.py`** : Permet de choisir un pseudo, d'envoyer des messages en continu et de recevoir ceux des autres utilisateurs avec la date et l'heure.

## Problèmes rencontrés et solutions

### 1. Choix du protocole : TCP plutôt qu'UDP
Pour transférer des données sur un réseau, il faut adapter le protocole au besoin. Pour de la vidéo en direct, perdre quelques images n'est pas grave, on utilise donc UDP. Pour du texte, il faut garder toute la cohérence : j'ai utilisé TCP pour que les données soient transférées de manière contrôlée et dans le bon ordre.

### 2. Découpage des flux TCP (Buffer + `\n`)
TCP ne voit pas les messages comme des phrases distinctes, mais comme un flux continu d'octets. Si j'envoie `"Abonnez-vous et partagez"`, le serveur peut le recevoir découpé n'importe comment (`"Ab o"`, puis `"nnez-vous et par"`, puis `"tagez"`).

Pour régler ça, j'ai ajouté une logique au-dessus de TCP : un buffer côté réception accumule les morceaux reçus jusqu'à tomber sur un caractère de fin (`\n`). Cela permet de réarranger les données et de reconstituer des phrases lisibles.

### 3. Gérer plusieurs clients en même temps
Un serveur classique bloque sur une seule connexion et ne peut pas discuter avec plusieurs utilisateurs simultanément. J'ai utilisé le multithreading (`threading.Thread`) : dès qu'un client se connecte, un thread dédié est lancé en parallèle pour le gérer. La liste des clients actifs est protégée par un verrou (`threading.Lock`) pour éviter les conflits lors des ajouts et déconnexions.

### 4. Écrire et écouter simultanément côté client
Côté client, attendre que l'utilisateur tape un message avec `input()` bloque l'exécution du programme, ce qui empêche de recevoir les messages des autres pendant qu'on écrit. 

J'ai donc aussi utilisé le multithreading côté client :
* Le thread principal laisse l'utilisateur écrire et envoyer des messages indéfiniment.
* Un second thread tourne en arrière-plan (`daemon=True`) pour écouter le serveur en permanence et afficher les messages reçus avec l'horodatage (`datetime`).

## Utilisation

Aucune dépendance externe n'est nécessaire, uniquement Python 3.10+.

### 1. Lancer le serveur
Sur la machine hôte (par exemple sous Linux) :
```bash
python3 server.py
```

Pour récupérer l'adresse IP locale du serveur sous Linux afin d'y connecter d'autres machines sur le réseau :
```bash
hostname -I
```

### 2. Lancer un client
Dans `client.py`, renseigne l'adresse IP du serveur (`127.0.0.1` pour tester en local, ou l'IP locale du serveur sur le réseau), puis lance le script :
```bash
python3 client.py
```

Entre un pseudo pour démarrer. Tape `q` pour quitter la session.

## Concepts utilisés
* Sockets TCP (`AF_INET`, `SOCK_STREAM`, `SO_REUSEADDR`)
* Protocole applicatif simple sur flux TCP (framing par délimiteur)
* Programmation concurrente (`threading`, `Lock`)
* Réseau local multi-OS (Linux Ubuntu et Windows)
