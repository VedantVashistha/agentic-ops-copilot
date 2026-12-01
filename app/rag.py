import chromadb

_client = chromadb.Client()
_collection = _client.get_or_create_collection(name="company_policies")

if _collection.count() == 0:
    _collection.add(
        documents=[
            "Refunds are approved within 14 days for enterprise SaaS tiers if uptime falls below 99.9%.",
            "Enterprise SLA response time is 1 hour for Sev-1 incidents and 4 hours for Sev-2.",
            "Discounts above 20% require VP of Sales sign-off in writing.",
        ],
        ids=["doc1", "doc2", "doc3"],
    )


def search_policies(query: str) -> str:
    results = _collection.query(query_texts=[query], n_results=2)
    docs = results.get("documents") or [[]]
    return "\n".join(docs[0]) if docs[0] else "No matching policy found."
