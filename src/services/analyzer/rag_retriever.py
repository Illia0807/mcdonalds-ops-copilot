import os
from pathlib import Path

class RagRetriever:
    def __init__(self, kb_path: str = "data/kb"):
        self.kb_path = Path(kb_path)

    def get_relevant_instructions(self, device_type: str) -> str:
        """
        Ищет markdown файл, соответствующий типу устройства, 
        и возвращает его содержимое.
        """
        # Приводим к нижнему регистру (например, FREEZER -> freezer)
        file_name = f"{device_type.lower()}.md"
        file_path = self.kb_path / file_name

        if not file_path.exists():
            return ""

        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()