from app.services.es_service import setup_index, setup_analytics_index

if __name__ == "__main__":
    print("Recreating all indices with updated mappings and settings (V6)...")
    setup_index(recreate=True)
    setup_analytics_index(recreate=True)
    print("Done. All indices have been reset.")
    print("Please re-upload your products and sales data.")
