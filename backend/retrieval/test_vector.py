
from vector import VectorRetriever


retriever = VectorRetriever()

retriever.load_index()

questions = [

    "What are the symptoms of type 2 diabetes?",

    "How does diabetes cause chronic kidney disease?",

    "What tests are used to assess kidney function?",

    "What are the risk factors for hypertension?",

    "What are the indications of empagliflozin?"
]


for question in questions:

    print("\n" + "=" * 70)

    print("QUESTION:", question)

    print("=" * 70)

    results = retriever.search(
        question,
        top_k=3
    )

    for i, result in enumerate(results, 1):

        print(f"\nResult {i}")

        print("Title:", result["title"])

        print(
            "Similarity:",
            round(result["score"], 4)
        )

        print("Source:", result["source_name"])

        print("URL:", result["source_url"])

        print("Text:", result["text"][:500])
