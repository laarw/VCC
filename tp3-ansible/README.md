# TP3 - Ansible : Compte Rendu

## Exercice 1 & 2 : Architecture, connexion et Inventaire

**Inventaire des VM (adapté selon le DHCP) :**
- `web01` : 192.168.122.46 (Ubuntu 24.04)
- `db01` : 192.168.122.226 (Ubuntu 24.04)
- `s301` : 192.168.122.169 (Ubuntu 24.04)

**Test de connexion :**
La commande `ansible all -m ping` retourne `"ping": "pong"` sur les 3 machines.

**Questions de compréhension :**
- *Pourquoi aucun agent Ansible ?* 
  Ansible est "agentless" (sans agent). Il n'a pas besoin d'installer un logiciel spécifique sur les machines cibles. Il se contente d'utiliser le protocole SSH, qui est déjà installé par défaut sur la plupart des serveurs Linux.
- *Pourquoi Python et SSH ?* 
  SSH est utilisé pour le transport (établir la connexion sécurisée) et pour envoyer les instructions. Python est utilisé car les "modules" Ansible (les scripts qui font le travail) sont écrits en Python et ont besoin de l'interpréteur Python sur la machine cible pour s'exécuter.
- *Quelle différence entre groupe et hôte ?* 
  Un hôte est une machine spécifique (ex: web01). Un groupe est un ensemble d'hôtes (ex: webservers) qui permet d'appliquer des configurations communes à plusieurs machines en même temps.

## Exercice 3 : Commandes ad hoc

Nous avons exécuté plusieurs commandes ad hoc, notamment :
- `ansible all -m ping`
- `ansible all -m command -a "df -h"`
- `ansible all -m package -a "name=git state=present" -b` (Résultat : `ok` ou `changed`)

**Questions de compréhension :**
- *Différence entre `command`, `package` et `file` ?*
  - `command` exécute une commande shell basique sur la cible (ne gère pas les redirections).
  - `package` est un module intelligent qui détecte le gestionnaire de paquets de l'OS (apt, dnf, yum) pour installer ou vérifier un logiciel.
  - `file` gère les propriétés des fichiers et dossiers (création, permissions, propriétaire) de manière idempotente.

## Exercice 4 : Premier playbook

Le fichier `playbooks/common.yml` a été créé. Il installe `git`, `curl`, `vim`, crée le dossier `/opt/fsaccloud` et l'utilisateur `etudiant`.

**Idempotence :**
Lors de la première exécution, les tâches sont `changed`. Lors de la deuxième exécution, le résultat affiche `changed=0`, ce qui prouve que le playbook est idempotent (il ne fait rien si l'état est déjà correct).

**Questions de compréhension :**
- *Différence entre play et task ?* 
  Un **play** (ou "jeu") est un ensemble de tâches appliquées à un groupe d'hôtes spécifique. Une **task** (tâche) est une action unique (comme installer un paquet ou créer un fichier) au sein d'un play.
- *Que signifie `become` ?* 
  `become: true` indique à Ansible d'utiliser l'élévation de privilèges (sudo) pour exécuter les tâches en tant que root.

## Exercice 5 : Variables et facts

Le playbook `playbooks/facts.yml` a été créé. Il affiche le nom du projet (variable globale) et la distribution de l'OS (fact collecté par Ansible).

**Questions de compréhension :**
- *Différence entre variable et fact ?*
  Une **variable** est une donnée définie manuellement par l'utilisateur (ex: `project_name: FSACCloud`). Un **fact** est une information collectée automatiquement par Ansible sur la machine cible (ex: la version du noyau, l'adresse IP, la distribution).
- *Pourquoi externaliser ?*
  Externaliser les variables (dans `group_vars` ou `host_vars`) permet de réutiliser le même playbook pour différents environnements (dev, prod) sans modifier le code. On sépare la logique (le playbook) des données (les variables).

## Exercice 6 : Conditions et boucles

Les playbooks `multiplatform.yml` et `loops.yml` ont été créés.

**Résultats :**
- La tâche `apt` s'exécute sur Ubuntu, la tâche `dnf` est marquée `skipped` (ignorée).
- La boucle `loop` a permis de créer les utilisateurs `dev01`, `dev02` et `admin01` sur les 3 machines.

**Questions de compréhension :**
- *Pourquoi utiliser `when` ?* 
  Permet d'exécuter une tâche uniquement si une condition est vraie. C'est indispensable pour gérer des systèmes d'exploitation différents (ex: `apt` pour Debian, `dnf` pour RedHat) avec un seul playbook.
- *Que représente `item` ?* 
  `item` est la variable spéciale qui contient l'élément courant de la liste lors d'une boucle `loop`. À chaque itération, `item` prend la valeur de l'élément suivant (ex: `dev01`, puis `dev02`, etc.).


## Exercice 7 : Déployer Nginx

Le playbook `playbooks/web.yml` a été créé pour installer Nginx sur le groupe `webservers` (web01) et déployer une page HTML personnalisée.

**Résultat :**
`curl http://192.168.122.46` retourne bien la page `<h1>Bienvenue sur FSACCloud</h1>`.

**Questions de compréhension :**
- *Différence entre `started` et `enabled` ?*
  `state: started` démarre le service immédiatement (s'il ne tourne pas déjà). `enabled: true` configure le service pour qu'il démarre automatiquement à chaque redémarrage de la machine.

## Exercice 8 : Templates Jinja2

Les templates `templates/index.html.j2` et `templates/nginx.conf.j2` ont été créés, ainsi que les variables dans `inventory/group_vars/webservers.yml` (port 8080, nom de domaine, répertoire racine).

Le playbook `web.yml` déploie ces templates et configure Nginx.

**Résultat :**
`curl -H "Host: fsaccloud.local" http://192.168.122.234:8080` affiche la page générée dynamiquement.

**Questions de compréhension :**
- *Pourquoi utiliser `template` plutôt que `copy` ?*
  Le module `copy` copie un fichier tel quel. Le module `template` lit un fichier `.j2` et remplace les expressions `{{ variable }}` par les valeurs réelles avant d'envoyer le fichier sur la cible. C'est indispensable pour personnaliser les fichiers (IP, nom d'hôte, etc.).

## Exercice 11 : PostgreSQL et Vault

Le playbook `playbooks/database.yml` installe PostgreSQL sur `db01` et crée la base `fsaccloud` avec l'utilisateur `fsacapp`. Le mot de passe de l'utilisateur est stocké de manière chiffrée dans `inventory/group_vars/dbservers/vault.yml` via Ansible Vault.

**Résultat :**
Les commandes `sudo -u postgres psql -c "\l"` et `\du` confirment la création de la base et de l'utilisateur.

**Questions de compréhension :**
- *Pourquoi ne pas utiliser `postgres` pour une application ?*
  Le compte `postgres` est le superutilisateur de la base de données. S'il est compromis, toute la base est compromise. Un compte applicatif (comme `fsacapp`) a des droits limités (pas de création de base, pas de superutilisateur), ce qui limite les dégâts en cas de faille.
- *Pourquoi Vault et `no_log` ?*
  Vault chiffre le mot de passe sur le disque (dans le code source), empêchant quiconque lit le fichier de le voir en clair. `no_log: true` empêche Ansible d'afficher le mot de passe dans les logs de sortie lors de l'exécution du playbook.

## Exercice 12 : MinIO (Stockage objet S3)

Un rôle `minio` complet a été créé avec les binaires `minio` et `mc`, les templates systemd, et les variables par défaut.

**Résultat :**
Le service MinIO est actif sur `s301` (ports 9000 et 9001). La commande `curl http://localhost:9000/minio/health/live` retourne un code 200.
