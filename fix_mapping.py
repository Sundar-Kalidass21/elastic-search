from app.services.es_service import setup_analytics_index

if __name__ == "__main__":
    print("Recreating analytics index with correct mapping...")
    setup_analytics_index(recreate=True)
    print("Done. Please re-upload your sales data.")
