def response_node(state):

    if state["approved"]:

        print("\nFinal Response:")
        print(state["ai_response"])

        return {
            "status": "completed"
        }

    print("\nResponse rejected by human.")

    return {
        "status": "rejected"
    }