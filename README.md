# Udshed Admin

Centre de contrôle d'Udshed, installé sur le seul site du propriétaire : clients, sites, licences,
livraison des licences et indicateurs agrégés des sites clients.

Conception : `apps/udshed/docs/udshed_admin/04-conception-udshed-admin.md`.

## Prérequis

- L'application `udshed` présente dans le bench (son code de licence est utilisé), **sans** être
  installée sur le site d'administration.
- Pour signer des licences de production : la clé secrète Ed25519 dans un fichier hors de la base et
  hors de tout dépôt, avec son chemin dans le `site_config.json` du site d'administration :

  ```json
  "udshed_cle_secrete_production": "/chemin/privé/udshed_production.pem"
  ```

  Les licences de développement (sites `*.localhost`) utilisent la clé de développement de l'équipe
  (`~/.config/udshed/cle_developpement.pem`).

## Installation (développement)

```bash
bench new-site admin.localhost
bench --site admin.localhost install-app udshed_admin
```

## Licence

Propriétaire — voir `license.txt`.
