# Entretien Data Engineering V2 — Pipeline de rendez-vous

[English version](README.md)

**Durée : 60 minutes · Script Python ou notebook · Données entièrement fictives**

Construisez un pipeline reproductible qui réconcilie des rendez-vous avec leurs mises à jour, les enrichit avec des référentiels, puis produit un fichier Parquet propre. Nous évaluons votre raisonnement et votre code, au-delà de la réussite des tests.

## Avant l’entretien

Vous pouvez cloner ce dépôt, installer les dépendances, examiner les formats des sources et lire l’énoncé et les tests. Développez le pipeline pendant l’entretien. Désactivez les assistants IA, notamment Copilot et ChatGPT. La documentation des bibliothèques est autorisée.

Utilisez Python **3.10 ou plus récent** dans un environnement dédié :

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell : .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Pour un notebook, installez `requirements-notebook.txt`, lancez `python -m jupyterlab` et sélectionnez le noyau Python de cet environnement. `main.ipynb` est un point de départ facultatif. Redémarrez le noyau et exécutez **Run All** avant de présenter le résultat.

## Sources

Les fichiers sont fournis dans `data/` : aucun accès cloud ni téléchargement n’est nécessaire. Examinez leurs **séparateurs, encodages et types**. Les référentiels peuvent contenir des doublons et des espaces autour des valeurs.

| Fichier | Rôle | Colonnes |
|---|---|---|
| `appointments.csv` | Rendez-vous initiaux | `appointment_id`, `practitioner_id`, `clinic_id`, `starts_at`, `duration_minutes`, `status`, `updated_at` |
| `appointment_updates.jsonl` | Mises à jour, un objet JSON par ligne | Mêmes colonnes de rendez-vous |
| `practitioners.parquet` | Référentiel des praticiens | `practitioner_id`, `specialty` |
| `clinics.txt` | Référentiel des établissements | `clinic_id`, `clinic_name`, `city` |

Chaque mise à jour est un **enregistrement complet qui remplace le précédent**, et non une modification partielle. Elle peut introduire un rendez-vous absent du CSV. Aucun fichier n’est trié par date de mise à jour. Un rendez-vous peut apparaître plusieurs fois dans les deux fichiers.

## Règles à appliquer

1. **Normaliser :** supprimez les espaces en début et fin des textes et passez les statuts en minuscules. Les identifiants sont des chaînes : conservez les zéros initiaux, sans conversion numérique. Normalisez et dédupliquez les référentiels. Après normalisation, les lignes ayant la même clé ont des attributs identiques ; ces données ne contiennent pas de références contradictoires.
2. **Repérer les lignes exploitables :** une ligne sans `appointment_id` ou avec un `updated_at` non interprétable est inexploitable. Excluez-la avant de comparer les versions. Elle ne remplace pas une ancienne ligne exploitable. Une ligne cumulant les deux défauts ne compte qu’une fois.
3. **Choisir le dernier état :** réunissez les deux sources de rendez-vous et retenez, pour chaque identifiant, la ligne ayant le plus grand `updated_at`, comparé comme un **instant UTC**. L’ordre des fichiers ne doit pas influencer le résultat. Les doublons ayant le même instant de mise à jour ont un contenu normalisé identique : l’un ou l’autre peut être retenu.
4. **Valider ce dernier état :** conservez uniquement les statuts `scheduled` et `completed`, avec un `starts_at` interprétable, une durée numérique finie, entière et strictement positive, et des identifiants présents dans les deux référentiels. Excluez les statuts `cancelled`, les statuts inconnus et les autres derniers états invalides. **Ne restaurez pas une ancienne version valide.** Un rendez-vous annulé peut être conservé si une mise à jour plus récente le remet à `scheduled` ou `completed`.
5. **Dates et durées :** convertissez les dates en dates UTC avec fuseau horaire. Une date sans fuseau, si vous en rencontrez une, est considérée comme UTC. Une durée comme `30` ou `30.0` vaut 30 minutes ; les valeurs vides, non numériques, fractionnaires, nulles, négatives ou infinies sont invalides. Les durées de ces fichiers tiennent dans un entier signé de 64 bits.
6. **Enrichir et sauvegarder :** ajoutez la spécialité et les informations de l’établissement sans multiplier les lignes. Produisez une ligne par rendez-vous conservé, triée par `appointment_id`. Une nouvelle exécution remplace les sorties au lieu d’ajouter des lignes.

## Livrables

Implémentez `run_pipeline()` dans `main.py`, avec des fonctions/modules supplémentaires si utiles, ou réalisez un pipeline équivalent dans un notebook. Ne modifiez pas les données ni les tests fournis.

### `results/final.parquet`

Utilisez exactement ces colonnes, dans cet ordre, **sans valeur nulle ni chaîne vide** :

| Colonnes | Type attendu |
|---|---|
| `appointment_id`, `practitioner_id`, `clinic_id` | Chaînes conservant les zéros initiaux |
| `specialty`, `clinic_name`, `city` | Chaînes |
| `starts_at_utc` | Date UTC avec fuseau horaire |
| `duration_minutes` | Entier |
| `status` | Chaîne : `scheduled` ou `completed` |
| `updated_at_utc` | Date UTC avec fuseau horaire |

Les chaînes peuvent utiliser les types pandas object, pandas string ou Arrow string. Les dates UTC peuvent être précises à la microseconde ou à la nanoseconde. `config.py` indique les chemins et l’ordre des colonnes.

### `results/summary.json`

Écrivez un objet JSON contenant exactement ces six compteurs entiers positifs ou nuls :

| Clé | Définition |
|---|---|
| `input_rows` | Toutes les lignes de rendez-vous du CSV et du JSONL, doublons compris |
| `unusable_update_rows` | Lignes exclues par la règle 2 |
| `superseded_rows` | Lignes exploitables supprimées pour ne conserver qu’un dernier état par rendez-vous, copies en double comprises |
| `latest_appointments` | Rendez-vous distincts après la règle 3, avant la règle 4 |
| `excluded_appointments` | Derniers états exclus par la règle 4 ; comptez chaque rendez-vous une seule fois |
| `output_rows` | Nombre de lignes du résultat final |

Les compteurs doivent se réconcilier :

```text
input_rows = unusable_update_rows + superseded_rows + latest_appointments
latest_appointments = excluded_appointments + output_rows
```

## Exécution et vérification

```bash
python main.py
python -m pytest -q
# Raccourcis équivalents : make run ; make test
```

Le squelette ne contient volontairement aucune solution. `python main.py` demande de l’implémenter et les tests de sortie échouent tant que les livrables sont absents. Les tests inspectent les fichiers produits et fonctionnent aussi avec un notebook. Pour un autre dossier de sortie : `python -m pytest -q tests --output-dir /chemin/vers/results`.

À la fin, lancez le pipeline, montrez les vérifications et expliquez le choix du dernier état, les exclusions et la gestion des doublons de jointure. Vous pouvez ajouter vos propres tests. Aucun tableau de bord, image Docker ou déploiement cloud n’est demandé.

Répartition indicative : 10 minutes de compréhension, 35 de développement, 10 de vérification et 5 d’explication. Une solution partielle peut être valorisée si le raisonnement est clair.
