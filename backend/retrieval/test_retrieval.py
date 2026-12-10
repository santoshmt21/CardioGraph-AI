
import time

from retrieval.hybrid import HybridRetriever


retriever = HybridRetriever()

questions = [

    "What are the symptoms of type 2 diabetes?",

    "How is type 2 diabetes related to "
    "diabetic kidney disease?",

    "What is the relationship between "
    "type 2 diabetes and eGFR?",

    "What are the complications of hypertension?",

    "What is chronic kidney disease?",

    "What are the risk factors for type 2 diabetes?"
]


for question in questions:

    start = time.perf_counter()

    result = retriever.retrieve(
        question,
        mode="auto",
        top_k=3
    )

    latency = time.perf_counter() - start

    print("\n" + "=" * 70)

    print("QUESTION:", question)

    print("MODE:", result["mode"])

    print("REASON:", result["routing_reason"])

    print("ENTITIES:", [

        entity["name"]
        for entity in result["entities"]

    ])

    print("FALLBACK:", result["fallback_used"])

    print("\nGRAPH RESULTS:")

    for edge in result["graph_results"]:

        print(

            edge["source_entity"],

            "--" + edge["relationship"] + "-->",

            edge["target_entity"]
        )

        print("Evidence:", edge["evidence"])

        print("Source:", edge["source_url"])

    print("\nMULTI-HOP PATHS:")

    for path in result["paths"]:

        print(" -> ".join(path["names"]))

        print("Hops:", path["hops"])

    print("\nVECTOR RESULTS:")

    for item in result["vector_results"]:

        print(

            item["title"],

            "| Similarity:",

            round(item["score"], 4)
        )

        print("Source:", item["source_url"])

    print("\nRetrieval latency:", round(latency, 3), "sec")
