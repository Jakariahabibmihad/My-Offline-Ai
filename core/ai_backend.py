import requests

class AIBackend:
    @staticmethod
    def call_offline_ai(model_path, messages, temperature):
        # নোটিশ: llama.cpp সার্ভার অলরেডি ব্যাকগ্রাউন্ডে রান করছে, 
        # তবে আপনি চাইলে সিলেক্টেড মডেল পাথ এখানে পাস করতে পারেন।
        payload = {
            "messages": messages,
            "temperature": temperature,
            "stream": False
        }
        try:
            response = requests.post(
                "http://127.0.0.1:8080/v1/chat/completions",
                json=payload,
                timeout=120
            )
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            else:
                return f"Error: Local AI server returned status {response.status_code}"
        except Exception as e:
            return f"Connection Error: Make sure `jhm` local server is running! ({e})"

    @staticmethod
    def call_online_ai(api_key, messages, temperature):
        headers = {"Authorization": f"Bearer {api_key}"}
        payload = {
            "model": "gpt-4o-mini",
            "messages": messages,
            "temperature": temperature
        }
        try:
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                json=payload,
                headers=headers,
                timeout=60
            )
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            else:
                return f"Online API Error: {response.text}"
        except Exception as e:
            return f"Online Connection Error: {e}"
