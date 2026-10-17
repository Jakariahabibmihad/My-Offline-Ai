import os

class StorageManager:
    @staticmethod
    def read_file(file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return None

    @staticmethod
    def fetch_web_search(query):
        try:
            from duckduckgo_search import DDGS
            with DDGS() as ddgs:
                results = [r['body'] for r in ddgs.text(query, max_results=3)]
                if results:
                    return "\n\n[Live Web Search Context (RAG)]:\n" + "\n".join(results)
        except Exception:
            return "\n\n[Web Search Note]: Install 'duckduckgo_search' for live internet RAG."
        return ""
