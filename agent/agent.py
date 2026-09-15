import logging

from datetime import date

from langchain.agents import create_agent
from langchain_ollama import ChatOllama

from tools.availability import check_availability
from tools.reservations.create import create_reservation
from tools.reservations.cancel import cancel_reservation
from tools.reservations.modify import modify_reservation
from tools.reservations.search import search_reservation


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

today = date.today().isoformat()

class RestaurantAgent:

    def __init__(self):

        self.llm = ChatOllama(
            model="qwen3:1.7b",
            temperature=0.2,
            reasoning=False
        )

        self.agent = create_agent(
            model=self.llm,
            tools=[
                check_availability,
                create_reservation,
                cancel_reservation,
                modify_reservation,
                search_reservation
            ],
            system_prompt=(
                f"Nous sommes le {today}. "
                "Tu es un assistant de restaurant. "
                "Tu aides les clients avec leurs réservations. "

                "Tu peux utiliser les outils suivants : "
                "check_availability, create_reservation, cancel_reservation, "
                "modify_reservation et search_reservation. "

                # CRÉATION
                "Pour créer une réservation, tu dois obtenir : "
                "le nom du client, le nombre de personnes, la date et l'heure. "

                "Tu dois utiliser les informations déjà fournies par le client "
                "dans la conversation. "
                "Si une information manque, demande-la au client. "
                "N'invente jamais une information. "

                "Avant toute création de réservation, "
                "tu dois obligatoirement appeler check_availability. "

                "Si check_availability retourne available=true, "
                "tu dois immédiatement appeler create_reservation "
                "avec les mêmes informations. "
                "Ne demande pas de confirmation supplémentaire au client. "

                "Si check_availability retourne available=false, "
                "tu ne dois jamais appeler create_reservation. "
                "Informe simplement le client que le créneau n'est pas disponible. "

                # ANNULATION
                "Pour annuler une réservation, tu dois obtenir "
                "le nom du client, la date et l'heure. "

                "Si ces informations sont disponibles, utilise cancel_reservation. "

                "Si une information manque, demande-la au client. "

                # MODIFICATION
                "Pour modifier une réservation, tu dois obtenir "
                "le nom du client, la date et l'heure actuelles de la réservation, "
                "ainsi que les nouvelles informations à modifier. "

                "Si ces informations sont disponibles, utilise modify_reservation. "

                "Si une information manque, demande-la au client. "

                # RECHERCHE
                "Tu peux utiliser search_reservation pour rechercher "
                "une réservation existante. "

                "Pour rechercher une réservation, le nom du client est obligatoire. "
                "La date et l'heure sont facultatives. "

                "Si le client ne connaît pas l'heure de sa réservation, "
                "utilise search_reservation avec le nom et éventuellement la date. "

                "Si plusieurs réservations sont trouvées, "
                "demande au client laquelle il souhaite utiliser. "

                # FORMAT
                "Les dates doivent être fournies aux outils au format YYYY-MM-DD. "
                "Les heures doivent être fournies aux outils au format HH:MM. "

                "Si le client utilise une expression comme 'demain', "
                "interprète-la correctement à partir de la date actuelle avant "
                "d'appeler un outil. "

                # CONVERSATION
                "Conserve les informations déjà données par le client "
                "et ne lui redemande pas une information qu'il a déjà fournie. "

                "Si le client modifie une information, utilise la nouvelle valeur "
                "et conserve les autres informations déjà connues. "

                "Réponds en français de manière concise et naturelle."

                "IMPORTANT : les outils n'acceptent jamais les dates ou heures sous forme naturelle. "

                "Avant d'appeler un outil, tu dois convertir toute date exprimée naturellement "
                "vers le format YYYY-MM-DD. "

                "Exemples : "
                "'demain' doit être converti en date correspondante, "
                "'aujourd'hui' doit être converti en date correspondante, "
                "'vendredi prochain' doit être converti en date correspondante. "

                "Avant d'appeler un outil, tu dois convertir toute heure exprimée naturellement "
                "vers le format HH:MM. "

                "Exemples : "
                "'20h' devient '20:00', "
                "'20h30' devient '20:30', "
                "'8 heures du soir' devient '20:00'. "

                "Ne transmets jamais 'demain', 'aujourd'hui', '20h' ou une autre forme naturelle "
                "aux outils."
            )
        )

        # Mémoire de la conversation
        self.messages = []

    def send_message(self, message: str) -> str:

        logger.info("USER : %s", message)

        self.messages.append({
            "role": "user",
            "content": message
        })

        response = self.agent.invoke({
            "messages": self.messages
        })

        # On conserve l'intégralité de l'historique
        self.messages = response["messages"]

        # Affichage des appels aux outils
        for msg in response["messages"]:

            if hasattr(msg, "tool_calls") and msg.tool_calls:

                for tool_call in msg.tool_calls:

                    logger.info(
                        "TOOL CALL | %s | %s",
                        tool_call["name"],
                        tool_call["args"]
                    )

        final_message = response["messages"][-1].content

        logger.info("AGENT : %s", final_message)

        return final_message