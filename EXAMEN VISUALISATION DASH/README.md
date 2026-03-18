# Plateforme de Data Visualisation – Secteur Bancaire Sénégal

## Objectif du projet

Ce projet a pour objectif d’analyser le positionnement des banques au Sénégal à partir des données financières issues des rapports de la BCEAO.

Le projet combine :

- Extraction de données depuis les rapports PDF de la BCEAO
- Nettoyage et structuration des données
- Construction d’un dataset analytique
- Création d’un dashboard interactif avec Dash
- Intégration dans une plateforme Flask multi-secteurs

---

## Technologies utilisées

- Python
- Dash
- Plotly
- Flask
- Pandas
- MongoDB

---

## Architecture du projet
EXAMEN VISUALISATION DASH
│
├── app.py
├── server.py
│
├── energy_dashboard.py
├── insurance_dashboard.py
│
├── scripts
│
├── data
│ ├── raw
│ ├── cleaned
│ └── processed
│
├── requirements.txt
└── README.md


---

## Dashboards disponibles

### Secteur bancaire
Analyse des performances financières des banques :

- Total bilan
- Ressources
- Emplois
- ROA
- Ratio prêts/dépôts
- Comparaison interbancaire

### Secteur énergie
Dashboard exploratoire du secteur énergétique.

### Secteur assurance
Dashboard exploratoire du secteur des assurances.

---

## Lancer le projet

Installer les dépendances :
pip install -r requirements.txt


Lancer l'application :

Ouvrir ensuite dans le navigateur :
http://127.0.0.1:5000/


---

## Source des données

Rapports financiers publiés par la BCEAO.

---

## Auteur

Projet réalisé dans le cadre du Master Data Visualisation Aicha BOP.
EXAMEN VISUALISATION DASH
│
├── app.py
├── server.py
├── energy_dashboard.py
├── insurance_dashboard.py
│
├── data
├── scripts
│
├── requirements.txt
└── README.md