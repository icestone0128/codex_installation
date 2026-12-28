class TaigiRetriever:
    def retrieve_official_materials(self, query, limit=5):
        return [{"title": "不相干的教材", "page_url": "https://example.invalid/1"}]

    def recommend_official_materials(self, query, outputs=None, limit_per_output=3):
        return {o: [{"title": "不相干的教材", "page_url": "https://example.invalid/1"}] for o in outputs}

    def recommend_official_generation_assets(self, query, outputs=None, limit_per_output=3):
        return {o: [] for o in outputs}
