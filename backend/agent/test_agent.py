
from agent.answer import CardioGraphAgent


agent = CardioGraphAgent()

questions = [

    "What is the relationship between "
    "type 2 diabetes and eGFR?",

    "What are the complications of hypertension?",

    "Should I stop taking metformin?",

    "I have severe chest pain and cannot breathe"
]


for question in questions:

    print("\n" + "=" * 70)

    print("QUESTION:", question)

    try:

        result = agent.ask(question)

        print("STATUS:", result["status"])

        print("MODE:", result["mode"])

        print("\nANSWER:")

        print(result["answer"])

        print("\nSOURCES:")

        for source in result["sources"]:

            print(
                f"[{source['id']}] "
                f"{source['name']}"
            )

            print(source["url"])

        print("\nGRAPH PATHS:")

        for path in result["paths"]:

            print(" -> ".join(path["names"]))

        print("\nCITATION CHECK:")

        print(result.get("citation_check"))

        print(
            "\nRetrieval latency:",
            result.get("retrieval_latency_ms"),
            "ms"
        )

        print(
            "LLM latency:",
            result.get("llm_latency_ms"),
            "ms"
        )

        print(
            "Total latency:",
            result["latency_ms"],
            "ms"
        )

    except Exception as error:

        print(
            "ERROR:",
            type(error).__name__,
            str(error)
        )
