# Exercice 7 : snapshot, clone, image

7.1 Le fichier créé après le snapshot disparaît à la restauration.
7.2 Un fichier créé dans ct-clone n'apparaît pas dans ct01 : le clone est indépendant.
7.3 Nettoyé avant publication : clés SSH d'hôte, authorized_keys, historiques shell,
cache APT, état et journaux Cloud-Init, machine-id.
Test : ct-test-image démarre depuis bd2c-ubuntu avec un nouveau machine-id.
