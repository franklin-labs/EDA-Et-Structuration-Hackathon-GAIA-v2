# 🌾 AgriAdvisor AI - Assistant de Transition Écologique Agricole

AgriAdvisor AI est une plateforme intelligente d'aide à la décision pour les conseillers agricoles et les exploitants. Elle permet de simuler des scénarios de transition écologique (autonomie fourragère, empreinte carbone, biodiversité) en s'appuyant sur les données réelles du réseau **INOSYS** et une orchestration multi-agents de pointe.

---

## 🚀 Démarrage Rapide

### 1. Installation des dépendances
```bash
pip install -r requirements.txt
```

### 2. Configuration
Créez un fichier `.env` à la racine et ajoutez votre clé [Groq](https://console.groq.com/) :
```env
GROQ_API_KEY=gsk_votre_cle_ici
```

### 3. Lancement du Système (BACKEND)
**C'est l'étape indispensable pour activer l'IA et les simulations :**
```bash
python backend_impl.py
```
*Le serveur tourne sur `http://localhost:8000`.*

### 4. Accès à l'Interface (FRONTEND)
Ouvrez simplement le fichier suivant dans votre navigateur :
`frontend_impl.html`

---

## 🤖 Orchestration Multi-Agents (Benchmark 100%)

Le système utilise une architecture de pointe pour garantir des réponses fiables et actionnables :

1. **Routeur Intelligent** : Analyse l'intention de l'utilisateur et mobilise les experts nécessaires.
2. **Experts Spécialisés** (Llama-3.3-70b / Llama-3.1-8b) :
   - **Agronome** : Expertise K-Type et autonomie fourragère.
   - **Éco-Conseiller** : Spécialiste PAC et leviers économiques.
   - **Carbone & Bio** : Diagnostic empreinte carbone et biodiversité.
   - **Technique** : Conseils opérationnels et mise en œuvre.
   - **Chercheur Web** : Accès en temps réel aux dernières actualités agricoles.
3. **Agent de Synthèse** : Compile les analyses en un rapport structuré et cohérent.
4. **Agent Valideur (Audit)** : Vérifie la réponse finale selon un **Benchmark de 15 critères** de fiabilité.

---

## ✅ Benchmark de Fiabilité (15 Critères)

Chaque réponse est auditée sur :
1. **Exactitude** | 2. **Actualité** | 3. **Sources** | 4. **Pertinence** | 5. **Actionnabilité**
6. **Clarté** | 7. **Zéro Hallucination** | 8. **Consistance** | 9. **Transparence** | 10. **Sécurité**
11. **Adaptabilité** | 12. **Précision Quantitative** | 13. **Validation Croisée** | 14. **Résumé** | 15. **Évolutivité**

---

## 📊 Fonctionnalités Clés

- **Simulation INOSYS** : Ajustez vos pratiques (ex: part d'herbe) et voyez l'impact instantané.
- **Transparence Totale** : Visualisez le raisonnement des agents via les "Étapes de réflexion" (collapsibles).
- **Génération de Titre Auto** : Vos conversations sont nommées intelligemment selon le contexte.
- **Audit Qualité** : Un cycle de validation interne avec retries automatiques pour une précision maximale.

---

*Développé pour le Hackathon Agriculture 2026.*
