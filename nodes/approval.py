def approval_node(state):

    print("\n========== HUMAN APPROVAL ==========")

    print("\nAI Generated Response:")
    print(state["ai_response"])

    choice = input(
        "\nDo you approve this response? (yes/no): "
    ).strip().lower()

    if choice == "yes":
        return {
            "approved": True,
            "status": "approved"
        }

    return {
        "approved": False,
        "status": "rejected"
    }