# 8INF957 — Orchestrateur de génération de code IA guidé par les principes de la POO

![Cours](https://img.shields.io/badge/Cours-8INF957_POO_Avancée-1E3A8A?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Analyse](https://img.shields.io/badge/Analyse-Pylint_%7C_Radon-2EA44F?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)

Projet réalisé dans le cadre du cours **8INF957 — Programmation objet avancée**

## Description du projet

Les grands modèles de langage (LLM) génèrent rapidement du code fonctionnel, mais négligent fréquemment les bonnes pratiques d'architecture logicielle : fort couplage, classes monolithiques (*God Classes*), cascades conditionnelles (`if/elif/else`) et violation des principes SOLID.

Ce projet propose un outil d'orchestration en Python qui encadre la génération de code par l'IA grâce à une boucle de rétroaction automatisée combinant :
1. **Analyse statique (`Pylint`, `Radon`, `AST`) :** Évalue la qualité structurelle du code au repos (note globale, complexité cyclomatique, indice de maintenabilité, nombre de classes et utilisation d'interfaces).
2. **Analyse dynamique (`Pytest`, `time`) :** Vérifie en exécutant le code généré qu'il respecte toujours les règles métier et fonctionne sans erreur après chaque refactorisation.
3. **Refactorisation itérative guidée :** Injecte automatiquement les défauts architecturaux détectés dans un nouveau prompt pour contraindre l'IA à restructurer son code à l'aide de patrons de conception et de l'Inversion de Contrôle (IoC).

## Prérequis et Installation

### 1. Prérequis
* **Python 3.10** ou supérieur
* Une clé API gratuite **Groq** (disponible sur [console.groq.com](https://console.groq.com)) ou **Ollama** installé localement pour une exécution hors-ligne.

### 2. Cloner le dépôt
```bash
git clone https://github.com/Craftsman0001/IA-POO-code-orchestrator.git
```

### 3. Installer les librairies requises
```bash
pip install -r requirements.txt
```

### 4. Configurer les variables d'environnement
Créez un fichier `.env` à la racine du projet et renseignez votre clé API :
```env
API_KEY=votre_cle_api_ici
```

---

## Exécution du projet

Lancez le pipeline complet depuis la racine du projet :
```bash
python main.py
```

## Métriques évaluées

| Outil | Type d'analyse | Métriques extraites |
| :--- | :--- | :--- |
| **Pylint** | Statique | Note globale sur 10, détection des *Code Smells* et violations de conventions |
| **Radon** | Statique | Complexité cyclomatique maximale (McCabe) et indice de maintenabilité (/100) |
| **AST (natif)** | Statique | Nombre de classes, taille des classes et présence de classes abstraites (`ABC`) |
| **Pytest** | Dynamique | Taux de réussite des tests unitaires (%) et temps d'exécution (ms) |

---

## Équipe

- Dylan MARTY

- Nicolas DEFOUR

- Tefiniaina RAJAONSON