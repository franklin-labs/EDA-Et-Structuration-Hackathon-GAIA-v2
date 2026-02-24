# Guide Pratique : Implémentation de l'Agent IA Culture (Agent Pur)

Ce document explique comment mettre en œuvre une IA agentique "Pure" (sans modèle ML pré-entraîné) pour le conseil agricole, en se basant sur le raisonnement humain et l'explicabilité.

## 1. Pourquoi choisir l'Agent Pur ?
- **Référentiel Changeant** : Si les fiches INOSYS sont mises à jour chaque année, pas besoin de ré-entraîner un modèle.
- **Explicabilité Humaine** : L'IA doit expliquer *pourquoi* elle propose une transition (ex: "Selon la fiche technique #14...").
- **Faible Volume de Données** : Idéal si vous n'avez pas 5000 exemples de fermes pour entraîner un modèle.

## 2. Quels fichiers utiliser ?

Pour que l'agent fonctionne, vous devez préparer une **Base de Connaissances** :
1.  **Fiches_KTypes.json** : Un fichier contenant la description textuelle de chaque système (ex: "Système laitier de montagne, 80% herbe, production AOC").
2.  **Referentiel_Technique.pdf/md** : Les règles de calcul de l'autonomie, du carbone et de la biodiversité.
3.  **Prompt_System.txt** : Le "cerveau" de l'agent qui définit son rôle d'agronome expert.

## 3. Mise en Pratique : La Stratégie de "Slot Filling"

Pour atteindre un taux de précision de **98%**, l'agent ne doit jamais deviner. Il doit appliquer une logique de **collecte exhaustive** (Slot Filling) :

### Algorithme de l'Agent :
1.  **Vérification de l'Exhaustivité** : Avant toute analyse, l'agent compare les données reçues à la liste des "Champs Critiques" :
    - *Structure* : SAU, UMO, UGB, Nombre de Vaches Laitières (VL).
    - *Assolement* : Surface Culture, SFP, Herbe Permanente (PP), Herbe Temporaire (PT).
    - *Contexte* : Région, Filière principale.
2.  **Boucle de Questionnement** : Si un seul champ manque (ex: le nombre de VL est inconnu), l'agent **interrompt l'analyse** et pose une question directe au conseiller.
    - *Exemple* : "Pour vous donner un K-Type précis à 98%, j'ai besoin de connaître le nombre de vaches laitières (nb_vl). Pouvez-vous me le préciser ?"
3.  **Validation Interactive** : Une fois toutes les données réunies, l'agent présente un résumé et demande : "Confirmez-vous ces données avant que je lance l'identification du K-Type ?"

## 4. Implémentation de la Boucle Q&A (Logique Graphe)

Dans **LangGraph.js**, cela se traduit par un noeud de contrôle :

```javascript
// Noeud de contrôle de complétude
const checkCompleteness = (state) => {
  const required = ['sau', 'ugb', 'nb_vl', 'surf_pp', 'surf_pt'];
  const missing = required.filter(field => !state.farmData[field]);
  
  if (missing.length > 0) {
    return "ask_question"; // Direction vers le noeud de dialogue
  }
  return "analyze_ktype"; // Direction vers le noeud d'expertise
};
```

## 5. Stratégie pour une Précision de 98%

Pour garantir une précision quasi-parfaite, l'Agent Pur doit adopter une posture de **"Validation Système"** :

1.  **Zéro Hallucination** : L'agent a l'interdiction de créer des valeurs par défaut. S'il manque la surface en herbe temporaire (PT), il ne peut pas supposer qu'elle est à zéro.
2.  **Cross-Checking** : L'agent vérifie la cohérence des données (ex: la somme des surfaces PP + PT + Cultures doit être cohérente avec la SAU). S'il y a une erreur de calcul, il interroge le conseiller.
3.  **Approbation du K-Type** : Avant d'afficher le résultat final, l'agent propose : "D'après vos données, je suis sûr à 98% que vous êtes en K-Type **Laitier Plaine**. Est-ce bien ce que vous observez sur le terrain ?"

## 6. Implémentation de l'UI (Interface Chat)

Pour que le conseiller puisse discuter avec l'IA, voici la structure React recommandée :

### Composant `ChatAgent.jsx`
L'UI doit être de type "Perplexity" :
- **Zone de Chat** : Flux de messages en streaming.
- **Sources/Citations** : Petites vignettes indiquant sur quelle fiche INOSYS l'IA s'appuie.
- **Étapes de Réflexion** : Un accordéon "L'IA réfléchit..." qui montre le cheminement (ex: "1. Analyse des données", "2. Recherche K-Type", "3. Calcul d'impact").

```javascript
// Exemple de structure de message dans l'UI
const Message = ({ text, sources, steps }) => (
  <div className="chat-message">
    <div className="thought-process">{steps.map(s => <span>{s}</span>)}</div>
    <p>{text}</p>
    <div className="sources-list">Source: {sources.map(src => <a href={src.url}>{src.name}</a>)}</div>
  </div>
);
```

## 7. Comment l'Agent discute avec le Conseiller ?

L'agent ne se contente pas de répondre, il **propose des actions** :
- **Action 1** : "Voulez-vous que je simule le passage à 100% d'herbe sur cette exploitation ?"
- **Action 2** : "D'après la fiche #4, vous pourriez réduire vos coûts alimentaires de 15%. Voulez-vous voir le détail ?"

## 8. Stack Technique pour l'Agent Pur
- **Orchestrateur** : LangGraph.js (pour les boucles de raisonnement).
- **LLM** : GPT-4o ou Claude 3.5 Sonnet (pour la précision du raisonnement agricole).
- **Vector DB** : Pinecone ou ChromaDB (pour stocker le référentiel INOSYS).
- **Frontend** : React + Tailwind CSS + Framer Motion (pour une UI fluide).

---
*En résumé : L'Agent Pur transforme le conseiller en 'Pilote d'IA', où chaque décision est appuyée par une documentation officielle et expliquée en langage naturel.*
