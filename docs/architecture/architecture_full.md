# Architecture Agentique : AgriTransition avec LangGraph.js & React

Ce document détaille comment transformer le modèle de classification K-Type et le simulateur en un **agent IA conversationnel complexe** capable de raisonner, d'analyser et de conseiller les agriculteurs via une interface React moderne.

## 1. Vue d'Ensemble Technique

L'architecture repose sur un couplage entre :
- **Backend IA (Python/FastAPI)** : Héberge le modèle `.pkl` (Random Forest) et les calculs agro-écologiques.
- **Orchestration Agentique (LangGraph.js)** : Gère le flux de décision, la mémoire et l'appel aux outils.
- **Frontend (React.js)** : Interface utilisateur réactive avec streaming des réponses.

## 2. Implémentation de LangGraph.js

LangGraph permet de définir l'IA comme un graphe d'états (State Graph) plutôt que comme un simple chatbot linéaire.

### Structure du Graphe (State Definition)
```javascript
// State definition in LangGraph.js
const AgentState = {
  messages: [], // Historique de discussion
  farmData: null, // Données structurelles (SAU, UGB, etc.)
  currentKType: null, // K-Type identifié par le modèle .pkl
  analysisReady: false, // Flag de contrôle
};
```

### Noeuds du Graphe (Nodes)
1.  **Node: Analysis** : Appelle l'API Python pour prédire le K-Type à partir des données de la ferme.
2.  **Node: Decision** : Détermine si l'utilisateur pose une question technique, réglementaire ou demande une simulation.
3.  **Node: RAG (Retrieval)** : Cherche dans les fiches INOSYS (base vectorielle) les conseils spécifiques au K-Type.
4.  **Node: Simulator** : Simule les changements (ex: +10% d'herbe) si l'agent juge que c'est pertinent.

### Flux Logique (Edges)
L'agent peut boucler : si le K-Type change après une simulation, il retourne au noeud **Analysis** pour ré-évaluer les conseils.

## 3. Intégration du Modèle `.pkl` Existant

Pour profiter du modèle déjà entraîné :
- L'agent LangGraph utilise un **Tool (Outil)** nommé `predict_ktype`.
- Cet outil fait une requête `POST` vers le backend FastAPI existant.
- **Avantage** : Vous gardez la puissance de calcul de Python (Scikit-Learn) tout en ayant la flexibilité d'orchestration de JavaScript.

## 4. Architecture React.js (Frontend)

Dans React, on utilise des hooks pour gérer le flux de l'agent :

```javascript
// Exemple d'utilisation dans un composant React
const { messages, input, handleInputChange, handleSubmit } = useChat({
  api: '/api/agent/langgraph',
  body: {
    farmContext: currentFarmData // Envoi automatique des données du formulaire
  }
});
```

### Composants Clés :
- **ChatWindow** : Affiche les `reasoning_steps` (étapes de réflexion de l'agent).
- **InteractiveSidebar** : Affiche les badges K-Type et les graphiques mis à jour par l'agent.
- **ActionButtons** : Les boutons suggérés par l'agent (ex: "Simuler +20% d'herbe") déclenchent des fonctions React.

## 5. Optimisation Agentique

Pour rendre l'IA vraiment performante :
1.  **Mémoire de Travail** : L'agent doit se souvenir des simulations précédentes pour comparer les résultats.
2.  **Précision Chirurgicale** : L'agent ne doit pas inventer de chiffres. Il doit utiliser les sorties du modèle `.pkl` comme "vérité terrain".
3.  **Human-in-the-loop** : Permettre au conseiller de valider ou corriger une étape de raisonnement de l'agent avant que le conseil final ne soit affiché.

## 6. Mise en Place (Stack Recommandée)

- **LangChain.js / LangGraph.js** : Pour le moteur de l'agent.
- **Tauri ou Next.js** : Pour le framework d'application.
- **Pinecone ou ChromaDB** : Pour stocker les fiches techniques INOSYS et permettre une recherche sémantique (RAG).
- **FastAPI (Python)** : Pour servir le modèle `model_ktype.pkl`.

---
*Ce document sert de roadmap pour l'évolution du projet vers une solution IA de niveau production.*
