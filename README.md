# Agent vocal de réservation pour restaurants

Un assistant vocal qui prend, modifie, annule et retrouve des réservations de restaurant
en langage naturel, en français. **100 % local** : reconnaissance vocale, LLM et synthèse
vocale tournent sur la machine, sans aucune API payante.

> Projet personnel, en cours.

## Comment ça marche
```
micro ─► Silero VAD (détecte la fin de la phrase)
            │
            ▼
      faster-whisper small (transcription FR, CPU int8)
            │
            ▼
      agent LangChain + qwen3:1.7b (Ollama)
            │   appelle les outils ──► SQLite (tables, réservations)
            ▼
      Piper (voix fr_FR-tom-medium) ─► haut-parleur
```

L'agent décide seul quel outil appeler. Il convertit « demain à 20h » en `2026-12-10` / `20:00`,
redemande les informations manquantes et vérifie toujours la disponibilité avant de créer
une réservation.

## Outils de l'agent
| Outil | Rôle |
|---|---|
| `check_availability` | Cherche la plus petite table libre pour la date, l'heure et le nombre de personnes |
| `create_reservation` | Enregistre la réservation sur une table libre |
| `modify_reservation` | Change la date, l'heure ou le nombre de personnes, après vérification du nouveau créneau |
| `cancel_reservation` | Annule à partir du nom, de la date et de l'heure |
| `search_reservation` | Retrouve une réservation à partir du nom (date et heure facultatives) |

## Stack
| Brique | Choix |
|---|---|
| Détection de voix | Silero VAD |
| Transcription | faster-whisper `small`, CPU, int8 |
| LLM | qwen3:1.7b via Ollama, raisonnement désactivé, température 0.2 |
| Orchestration | LangChain (`create_agent`, tool calling) |
| Données | SQLite |
| Synthèse vocale | Piper |

## Structure
```
agent/agent.py          agent LangChain, consignes et mémoire de conversation
tools/                  outils appelés par l'agent (disponibilité, réservations)
database/               schéma SQL et données d'exemple
init_db.py              crée restaurant.db
main.py                 mode texte (clavier)
voice.py                mode vocal (micro + haut-parleur)
```

## Lancer le projet
Prérequis : Python 3.12, [Ollama](https://ollama.com), Linux (la sortie audio utilise `aplay`).

```bash
ollama pull qwen3:1.7b
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python init_db.py

python main.py     # mode texte
```

Pour le mode vocal, placer la voix Piper dans `models/piper/fr_FR-tom-medium.onnx`, puis :
```bash
python voice.py
```

## Limites connues
- Mode « appuyer pour parler » : pas encore de conversation continue ni de téléphonie.
- La conversion des dates (« vendredi prochain ») repose sur le LLM, sans contrôle côté code.
- Un seul restaurant, et une réservation occupe une table sur un créneau exact (pas de durée).
- Pas de tests automatisés.

## Pistes
- Brancher l'agent sur une ligne téléphonique (SIP).
- Valider les dates et heures dans les outils plutôt que dans la consigne.
- Déployer l'agent dans un conteneur.
