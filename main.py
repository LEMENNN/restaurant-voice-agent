from agent.agent import RestaurantAgent


def main():

    agent = RestaurantAgent()

    print("Assistant restaurant lancé.")
    print("Tape 'quit' pour quitter.\n")

    while True:

        user_message = input("Vous : ")

        if user_message.lower() == "quit":
            break

        response = agent.send_message(user_message)

        print(f"Agent : {response}")


if __name__ == "__main__":
    main()