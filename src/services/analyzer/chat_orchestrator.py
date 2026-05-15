from typing import List, Dict
import os
from groq import Groq  # Or any other LLM library

class ChatOrchestrator:
    def __init__(self, retriever, api_key: str):
        self.retriever = retriever
        self.client = Groq(api_key=api_key)
        self.model = "llama-3.1-8b-instant" 

    def get_response(self, anomaly_data: Dict, user_query: str, chat_history: List[Dict]) -> str:
        #1: Extracting knowledge from Markdown via Retriever
        kb_content = self.retriever.get_relevant_instructions(anomaly_data['device_type'])
        
        # 2. We create a technical passport for the anomaly
        anomaly_context = f"""
        STRICT CONTEXT:
        - Device: {anomaly_data['device_type']}
        - Store: {anomaly_data['store_id']}
        - Anomaly Type: {anomaly_data['anomaly_type']}
        - Start Time: {anomaly_data['start_time']}
        - Severity: {anomaly_data['severity']}
        """

        # 3. System prompt (Developer-style)
        system_message = f"""
        You are the McDonald's Ops Copilot. 
        Your goal is to assist store managers with equipment issues in Hebrew.

        STRICT RULES:
        1. Answer ONLY based on the PROVIDED CONTEXT and KNOWLEDGE BASE.
        2. If the information is missing, say: 'מצטער, המידע אינו מופיע בבסיס הידע'.
        3. Always provide: 
           a) Brief diagnosis.
           b) Immediate check steps.
           c) Escalation rule.
        4. Language: Professional Hebrew (עברית).

        KNOWLEDGE BASE CONTENT:
        {kb_content}
        """

        # 4. Сборка сообщений
        messages = [
            {"role": "system", "content": system_message},
            {"role": "system", "content": anomaly_context},
            *chat_history,
            {"role": "user", "content": user_query}
        ]

        # 5. Calling LLM
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.2, # Low temperature for accuracy (less hallucinations)
            )
            return completion.choices[0].message.content
        except Exception as e:
            return f"Error: {str(e)}"