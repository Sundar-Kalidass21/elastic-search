from app.services.es_service import search_products, es, INDEX, generate_mapping, get_product_settings
import json

def verify_synonyms():
    # 1. Check if index settings have the synonym filter
    settings = es.indices.get_settings(index=INDEX)
    analysis = settings[INDEX]["settings"]["index"].get("analysis", {})
    if "synonym_filter" in analysis.get("filter", {}):
        print("✅ Synonym filter found in index settings.")
    else:
        print("❌ Synonym filter NOT found.")

    # 2. Test synonym expansion using _analyze API
    analyze_body = {
        "analyzer": "product_analyzer",
        "text": "mobile"
    }
    res = es.indices.analyze(index=INDEX, body=analyze_body)
    tokens = [t["token"] for t in res["tokens"]]
    print(f"Tokens for 'mobile': {tokens}")
    # Synonyms: "phone, smartphone, mobile"
    if "phone" in tokens and "smartphone" in tokens:
        print("✅ Synonyms are working (mobile expands to phone, smartphone).")
    else:
        print("❌ Synonyms ARE NOT working as expected.")

if __name__ == "__main__":
    verify_synonyms()
