from graph import create_graph


def main():
    graph, connection = create_graph()

    print("\n===================================")
    print("     LANGGRAPH AI WORKFLOW")
    print("===================================")

    print("\nType 'exit' to stop.")

    config = {
        "configurable": {
            "thread_id": "user_1"
        }
    }

    try:
        while True:
            user_input = input("\nYou: ")

            if user_input.lower() == "exit":
                break

            current_state = graph.get_state(config)
            existing_history = []
            if current_state and current_state.values:
                existing_history = current_state.values.get("history") or []

            initial_state = {
                "user_input": user_input,
                "ai_response": "",
                "approved": False,
                "status": "started",
                "history": existing_history,
            }

            result = graph.invoke(
                initial_state,
                config=config
            )

            print("\nAssistant:", result.get("ai_response", ""))
            print("Workflow Status:", result["status"])

    finally:
        connection.__exit__(None, None, None)


if __name__ == "__main__":
    main()