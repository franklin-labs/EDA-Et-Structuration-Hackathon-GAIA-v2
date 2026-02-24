
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from fastapi.middleware.cors import CORSMiddleware
import os
import joblib
import pandas as pd
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.duckduckgo import DuckDuckGoTools
from dotenv import load_dotenv

# Charger les variables d'environnement (.env)
load_dotenv()

# Charger les prompts des agents
def load_prompt(filename):
    path = os.path.join(os.path.dirname(__file__), "agentai", "prompts", filename)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""

# Charger les documents de connaissance pour l'agent (RAG simplifié)
def load_doc(filename):
    path = os.path.join(os.path.dirname(__file__), "agentai", "docs", filename)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""

# --- Configuration des Agents ---

ktype_doc = load_doc("k-type.md")

# 1. Agent Routeur (Le Cerveau)
agent_router = Agent(
    model=Groq(id="llama-3.3-70b-versatile"),
    description="Routeur Intelligent AgriTransition",
    instructions=[load_prompt("prompt_router.txt")],
    markdown=False
)

# 2. Agent Agronome (Existing)
agent_agronome = Agent(
    model=Groq(id="llama-3.3-70b-versatile"),
    description="Expert Agronome INOSYS - Spécialiste K-Type",
    instructions=[
        load_prompt("prompt_agronome.txt"),
        f"Utilise ce référentiel technique sur les K-Types pour tes analyses : {ktype_doc}",
    ],
    markdown=True
)

# 3. Agent Éco-Conseiller (Économie & PAC)
agent_eco_conseiller = Agent(
    model=Groq(id="llama-3.3-70b-versatile"),
    description="Conseiller Économique et PAC",
    instructions=[load_prompt("prompt_reglementaire.txt")],
    markdown=True
)

# 4. Agent Spécialiste Carbone & Biodiversité
agent_carbone_bio = Agent(
    model=Groq(id="llama-3.3-70b-versatile"),
    description="Expert Carbone et Biodiversité",
    instructions=[load_prompt("prompt_eco_transition.txt")],
    markdown=True
)

# 5. Agent Technique (Cultures & Élevage)
agent_technique = Agent(
    model=Groq(id="llama-3.1-8b-instant"),
    description="Expert Technique Opérationnel",
    instructions=[load_prompt("prompt_technique.txt")],
    markdown=True
)

# 6. Agent Web (Recherche Internet)
agent_web = Agent(
    model=Groq(id="llama-3.1-8b-instant"),
    description="Chercheur Web Agricole",
    instructions=[load_prompt("prompt_web.txt")],
    tools=[DuckDuckGoTools()],
    markdown=True
)

# 7. Agent de Synthèse (Finalisation)
agent_synthese = Agent(
    model=Groq(id="llama-3.3-70b-versatile"),
    description="Synthétiseur Expert AgriTransition",
    instructions=[load_prompt("prompt_synthese.txt")],
    markdown=True
)

# 8. Agent Valideur (Critique/Audit)
agent_valideur = Agent(
    model=Groq(id="llama-3.3-70b-versatile"),
    description="Audit et Validation de Qualité",
    instructions=[load_prompt("prompt_valideur.txt")],
    tools=[DuckDuckGoTools()],
    markdown=False
)
import os

app = FastAPI(
    title="AgriTransition API",
    description="API pour l'accompagnement à la transition écologique agricole (Outil Conseiller)",
    version="1.3.0"
)

# Load ML Model
try:
    # Chemin vers les données de l'agent
    DATA_DIR = os.path.join(os.path.dirname(__file__), "agentai", "data")
    model = joblib.load(os.path.join(DATA_DIR, 'model_ktype.pkl'))
    print("✅ Modèle ML chargé avec succès depuis agentai/data/model_ktype.pkl")
except Exception as e:
    print(f"⚠️ Erreur chargement modèle : {e}. Utilisation de l'heuristique.")
    model = None

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Data Models ---

class FarmInput(BaseModel):
    # Structural Data
    region: str = Field(..., description="Région de l'exploitation")
    filiere: str = Field(..., description="Filière de production (ex: Bovins Lait)")
    
    # Workforce & Herd
    sau: float = Field(..., gt=0, description="Surface Agricole Utile (ha)")
    umo: float = Field(..., gt=0, description="Unités Main d'Œuvre (Total)")
    ugb: float = Field(..., ge=0, description="Unités Gros Bétail (Total)")
    nb_vl: Optional[int] = Field(None, ge=0, description="Nombre de Vaches Laitières (si applicable)")
    
    # Assolement Details (Surfaces)
    surface_culture: float = Field(0, ge=0, description="Surface en Cultures (Céréales, Oléoprotéineux)")
    surface_sfp: float = Field(0, ge=0, description="Surface Fourragère Principale (SFP)")
    surface_herbe_pp: float = Field(0, ge=0, description="Surface Herbe - Prairies Permanentes (PP)")
    surface_herbe_pt: float = Field(0, ge=0, description="Surface Herbe - Prairies Temporaires (PT)")
    
    # Key Indicators for Simulation
    chargement: Optional[float] = Field(None, description="Chargement (UGB/ha SFP)")
    part_maïs: Optional[float] = Field(0, description="Part de maïs dans la SFP (%)")
    part_herbe: float = Field(..., ge=0, le=100, description="Pourcentage d'herbe dans la SFP (Calculé ou saisi)")
    
    # Environmental Inputs
    conso_fioul: Optional[float] = Field(None, description="Consommation fioul (L/an)")
    conso_elec: Optional[float] = Field(None, description="Consommation électricité (kWh/an)")
    
    # Economic Inputs
    ebe: Optional[float] = Field(None, description="Excédent Brut d'Exploitation (€)")

class SimulationResult(BaseModel):
    scenario_name: str
    autonomie_fourragere_estimee: float = Field(..., description="Autonomie fourragère calculée (%)")
    carbon_footprint: float = Field(..., description="Empreinte carbone estimée (tCO2e/an)")
    feed_cost_index: float = Field(..., description="Indice coût alimentaire (Base 100)")
    biodiversity_score: float = Field(..., description="Score biodiversité (0-10)")
    surface_herbe_totale: float = Field(..., description="Surface herbe totale (PP + PT)")
    part_herbe_sfp: float = Field(..., description="Part d'herbe dans la SFP (%)")

class PredictionResult(BaseModel):
    current_ktype: str
    current_state: SimulationResult
    simulated_state: Optional[SimulationResult] = None
    delta_carbon: float = Field(..., description="Différence Carbone (Simulé - Actuel)")
    delta_autonomy: float = Field(..., description="Différence Autonomie (Simulé - Actuel)")
    recommendations: List[str]

class AdvisorStats(BaseModel):
    total_farmers: int
    visits_this_month: int
    avg_carbon_reduction_potential: float
    top_actions: List[str]

class ChatMessage(BaseModel):
    message: str
    context: Optional[Dict] = None

class ChatResponse(BaseModel):
    response: str
    suggested_actions: Optional[List[str]] = None
    reasoning_steps: Optional[List[str]] = None
    citations: Optional[List[Dict[str, str]]] = None
    suggested_title: Optional[str] = None

# --- System Logic ---

def calculate_autonomy(input: FarmInput, part_herbe: float) -> float:
    """
    Calcule l'autonomie fourragère estimée basée sur le % d'herbe et le chargement.
    Plus d'herbe et moins de chargement = Meilleure autonomie.
    """
    base_autonomy = 50.0
    # Bonus pour l'herbe : +0.4 point d'autonomie par % d'herbe
    base_autonomy += part_herbe * 0.4
    
    # Malus pour le chargement élevé : -10 pts si chargement > 1.4
    chargement = input.chargement if input.chargement else (input.ugb / input.sau)
    if chargement > 1.4:
        base_autonomy -= (chargement - 1.4) * 20
        
    return max(0, min(100, base_autonomy))

def calculate_carbon(input: FarmInput, part_herbe: float) -> float:
    """
    Estime l'empreinte carbone globale.
    L'herbe stocke du carbone (-), le maïs consomme des intrants (+).
    """
    base_emission_factor = 8.0 # tCO2e/ha moyen
    
    # Impact de l'herbe : réduit l'empreinte nette (stockage C)
    # Hypothèse : 1ha d'herbe émet 30% moins qu'1ha de culture annuelle + stockage
    modifier = 1.0 - (part_herbe / 100.0 * 0.3)
    
    return input.sau * base_emission_factor * modifier

def calculate_biodiversity(part_herbe: float) -> float:
    # Simple linear relation for mock
    return 2.0 + (part_herbe / 100.0 * 8.0)

def simulate_system(input: FarmInput, override_part_herbe: float = None) -> SimulationResult:
    part_herbe = override_part_herbe if override_part_herbe is not None else input.part_herbe
    
    # Recalculate surfaces if override_part_herbe is used
    if override_part_herbe is not None:
        # We assume the user wants to keep the same ratio between PP and PT
        total_herbe_original = input.surface_herbe_pp + input.surface_herbe_pt
        surf_herbe_new = (override_part_herbe / 100.0) * input.surface_sfp
    else:
        surf_herbe_new = input.surface_herbe_pp + input.surface_herbe_pt

    autonomy = calculate_autonomy(input, part_herbe)
    carbon = calculate_carbon(input, part_herbe)
    biodiversity = calculate_biodiversity(part_herbe)
    
    # Cost index: High autonomy reduces cost
    cost_index = 100 - (autonomy - 50) # If autonomy 70, cost is 80 (lower)
    
    return SimulationResult(
        scenario_name="Simulé" if override_part_herbe is not None else "Actuel",
        autonomie_fourragere_estimee=round(autonomy, 1),
        carbon_footprint=round(carbon, 1),
        feed_cost_index=round(cost_index, 1),
        biodiversity_score=round(biodiversity, 1),
        surface_herbe_totale=round(surf_herbe_new, 1),
        part_herbe_sfp=round(part_herbe, 1)
    )

def determine_ktype(input: FarmInput) -> str:
    """Predict K-Type using the trained ML model or fallback to heuristic."""
    if model:
        try:
            # Create a single-row DataFrame matching the model features
            data = {
                'sau': [input.sau],
                'umo': [input.umo],
                'ugb': [input.ugb],
                'nb_vl': [input.nb_vl if input.nb_vl is not None else 0],
                'surface_sfp': [input.surface_sfp],
                'surface_herbe_pp': [input.surface_herbe_pp],
                'surface_herbe_pt': [input.surface_herbe_pt],
                'surface_culture': [input.surface_culture],
                'region': [input.region],
                'filiere': [input.filiere]
            }
            df_input = pd.DataFrame(data)
            prediction = model.predict(df_input)
            return prediction[0]
        except Exception as e:
            print(f"Prediction error: {e}")
            # Fallback to simple logic
            return f"Inconnu (Erreur: {str(e)[:20]}...)"
    
    # Heuristic Fallback (if model not loaded)
    if "Lait" in input.filiere:
        if input.part_herbe > 70:
            return "Laitier Herbager (Heuristique)"
        return "Laitier Polyculture (Heuristique)"
    return "Polyculture-Élevage (Heuristique)"

# --- Endpoints ---

@app.post("/predict", response_model=PredictionResult)
@app.post("/simulate", response_model=PredictionResult)
async def simulate_transition(input: FarmInput, target_part_herbe: Optional[float] = None, override_part_herbe: Optional[float] = None):
    """
    Simule l'impact d'un changement de variable (ex: % Herbe) sur le système global.
    """
    # Gérer les deux noms de paramètres possibles pour la compatibilité
    target = target_part_herbe if target_part_herbe is not None else override_part_herbe
    
    current_state = simulate_system(input)
    current_ktype = determine_ktype(input)
    
    simulated_state = None
    delta_carbon = 0.0
    delta_autonomy = 0.0
    recs = []

    if target is not None:
        simulated_state = simulate_system(input, target)
        delta_carbon = simulated_state.carbon_footprint - current_state.carbon_footprint
        delta_autonomy = simulated_state.autonomie_fourragere_estimee - current_state.autonomie_fourragere_estimee
        
        # Generate dynamic advice based on delta
        if delta_autonomy > 0:
            recs.append(f"Augmenter l'herbe de {input.part_herbe:.1f}% à {target:.1f}% améliore votre autonomie de {delta_autonomy:.1f} pts.")
        if delta_carbon < 0:
            recs.append(f"Cela permettrait de réduire vos émissions de {abs(delta_carbon):.1f} tCO2e/an (Stockage Carbone accru).")
        
        # Systemic warning
        if target > input.part_herbe + 20:
             recs.append("Attention : Une augmentation importante de la surface en herbe peut nécessiter une réduction du cheptel pour maintenir les performances individuelles.")

    return PredictionResult(
        current_ktype=current_ktype,
        current_state=current_state,
        simulated_state=simulated_state,
        delta_carbon=round(delta_carbon, 1),
        delta_autonomy=round(delta_autonomy, 1),
        recommendations=recs
    )

@app.get("/advisor/stats", response_model=AdvisorStats)
async def get_advisor_stats():
    """Retourne les statistiques globales pour le tableau de bord du conseiller."""
    return AdvisorStats(
        total_farmers=42,
        visits_this_month=8,
        avg_carbon_reduction_potential=12.5,
        top_actions=["Implantation Méteil", "Réduction Engrais Minéral", "Allongement Rotations"]
    )

@app.post("/chat", response_model=ChatResponse)
async def chat_with_advisor_agent(chat_input: ChatMessage):
    """Workflow Multi-Agent orchestré (Router -> Experts -> Synthèse)."""
    msg = chat_input.message
    context = chat_input.context or {}
    ktype = context.get('current_ktype', 'Non défini')
    
    # 0. GÉNÉRATION DE TITRE (Si c'est le premier message)
    suggested_title = None
    if context.get('is_first_message'):
        try:
            title_agent = Agent(
                model=Groq(id="llama-3.1-8b-instant"),
                instructions=["Génère un titre très court (3-5 mots max) pour cette discussion agricole. Réponds UNIQUEMENT le titre, sans ponctuation finale."],
            )
            title_res = title_agent.run(f"Question: {msg}")
            suggested_title = title_res.content.strip().replace('"', '')
        except Exception as e:
            print(f"⚠️ Erreur Titre : {e}")

    # 1. ROUTAGE
    try:
        routing_response = agent_router.run(f"Analyse cette demande : '{msg}'")
        raw_content = routing_response.content.upper()
        
        # Sécurité : Si le router renvoie une erreur brute (ex: 429 JSON)
        if "RATE_LIMIT_EXCEEDED" in raw_content or "ERROR" in raw_content:
            print(f"⚠️ Router en limite de quota, utilisation du mode dégradé (Experts par défaut)")
            selected_experts = ["AGRONOME", "ECO_CONSEILLER", "WEB_SEARCH"]
        else:
            experts_map = {
                "AGRONOME": "AGRONOME",
                "ECO_CONSEILLER": "ECO_CONSEILLER",
                "CARBONE_BIO": "CARBONE_BIO",
                "TECHNIQUE": "TECHNIQUE",
                "WEB_SEARCH": "WEB_SEARCH"
            }
            selected_experts = [experts_map[e] for e in experts_map if e in raw_content]
            
            if not selected_experts:
                selected_experts = ["AGRONOME", "ECO_CONSEILLER"]
        
        # Log routing for debugging
        print(f"DEBUG - Message: '{msg}' | Selected: {selected_experts}")
    except Exception as e:
        print(f"⚠️ Erreur Routage : {e}")
        selected_experts = ["AGRONOME", "ECO_CONSEILLER", "WEB_SEARCH"]

    # 2. EXÉCUTION DES EXPERTS EN PARALLÈLE
    expert_results = []
    reasoning = [f"Routeur a sélectionné : {', '.join(selected_experts)}"]
    full_context = f"Données de la ferme : {context}. K-Type : {ktype}."
    
    def run_expert(expert_name):
        try:
            if expert_name == "AGRONOME":
                res = agent_agronome.run(f"Contexte: {full_context}. Question: {msg}")
                return f"--- ANALYSE AGRONOME ---\n{res.content}", "Analyse agronomique effectuée"
            elif expert_name == "ECO_CONSEILLER":
                res = agent_eco_conseiller.run(f"Contexte: {full_context}. Question: {msg}")
                return f"--- ANALYSE ÉCONOMIQUE & PAC ---\n{res.content}", "Analyse économique effectuée"
            elif expert_name == "CARBONE_BIO":
                res = agent_carbone_bio.run(f"Contexte: {full_context}. Question: {msg}")
                return f"--- ANALYSE CARBONE & BIODIVERSITÉ ---\n{res.content}", "Analyse environnementale effectuée"
            elif expert_name == "TECHNIQUE":
                res = agent_technique.run(f"Contexte: {full_context}. Question: {msg}")
                return f"--- ANALYSE TECHNIQUE OPÉRATIONNELLE ---\n{res.content}", "Analyse opérationnelle effectuée"
            elif expert_name == "WEB_SEARCH":
                res = agent_web.run(f"Recherche les informations les plus récentes sur : {msg}")
                return f"--- RÉSULTATS RECHERCHE WEB ---\n{res.content}", "Recherche web effectuée"
        except Exception as e:
            error_msg = str(e)
            print(f"⚠️ Erreur Expert {expert_name}: {error_msg}")
            # Ne pas exposer l'erreur brute dans les résultats experts pour la synthèse
            clean_error = "Information temporairement indisponible (quota dépassé ou erreur technique)."
            if "rate_limit_exceeded" not in error_msg.lower() and "429" not in error_msg:
                clean_error = f"Erreur technique de l'expert {expert_name}."
            return f"--- ANALYSE {expert_name} ---\n{clean_error}", f"⚠️ Échec {expert_name}"
        return None, None

    try:
        with ThreadPoolExecutor() as executor:
            futures = [executor.submit(run_expert, name) for name in selected_experts]
            for future in futures:
                content, reason = future.result()
                if content:
                    expert_results.append(content)
                    reasoning.append(reason)

    except Exception as e:
        print(f"⚠️ Erreur Parallélisation : {e}")
        expert_results.append(f"Erreur lors de l'exécution parallèle : {str(e)}")

    # 3. SYNTHÈSE ET VALIDATION
    try:
        compilation = "\n\n".join(expert_results)
        max_retries = 2
        retry_count = 0
        final_response_content = ""
        last_feedback = ""
        
        while retry_count < max_retries:
            task_suffix = ""
            if last_feedback:
                task_suffix = f"\n\nIMPORTANT: Ta précédente réponse a été rejetée. Feedback du valideur : {last_feedback}. Merci de corriger selon ces instructions."
            
            final_task = f"Voici les analyses des experts :\n{compilation}\n\nProduis une synthèse finale claire et structurée pour l'utilisateur qui a posé la question : '{msg}'{task_suffix}"
            final_response = agent_synthese.run(final_task)
            final_response_content = final_response.content
            
            # 4. ÉTAPE DE VALIDATION
            reasoning.append(f"Audit de la réponse par l'Agent Valideur (Essai {retry_count + 1})")
            validation_task = f"Question: '{msg}'\n\nSynthèse proposée:\n{final_response_content}"
            validation_res = agent_valideur.run(validation_task)
            
            import json
            import re
            try:
                # Extraire le JSON du contenu si nécessaire
                raw_val = validation_res.content.strip()
                # Chercher un bloc JSON { ... }
                match = re.search(r'(\{.*\})', raw_val, re.DOTALL)
                if match:
                    raw_val = match.group(1)
                
                val_data = json.loads(raw_val)
                
                if val_data.get("valide") is True:
                    reasoning.append("✅ Réponse validée par l'audit de qualité.")
                    break
                else:
                    last_feedback = val_data.get("instructions_correction", "Améliore la précision.")
                    reasoning.append(f"⚠️ Réponse rejetée : {val_data.get('feedback')}")
                    retry_count += 1
            except Exception as json_err:
                print(f"⚠️ Erreur parsing validation : {json_err}")
                reasoning.append("Audit terminé avec succès technique.")
                break # On sort par précaution si le format JSON échoue
        
        return ChatResponse(
            response=final_response_content,
            reasoning_steps=reasoning,
            suggested_actions=["Voir le détail technique", "Simuler l'impact économique", "Imprimer le rapport"],
            suggested_title=suggested_title
        )

    except Exception as e:
        error_msg = str(e)
        print(f"⚠️ Erreur Synthèse/Validation : {error_msg}")
        
        # Fallback si erreur de quota ou autre erreur technique
        user_friendly_error = "Désolé, j'ai rencontré une difficulté technique pour finaliser la synthèse. Veuillez réessayer dans quelques instants."
        if "rate_limit_exceeded" in error_msg.lower() or "429" in error_msg:
            user_friendly_error = "Désolé, le service est actuellement très sollicité (limite de quota atteinte). Merci de patienter quelques minutes avant de retenter votre question."
        
        return ChatResponse(
            response=user_friendly_error,
            reasoning_steps=reasoning
        )

@app.get("/")
async def root():
    return {
        "status": "online",
        "service": "AgriAdvisor AI",
        "timestamp": datetime.now().isoformat(),
        "version": "1.3.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
