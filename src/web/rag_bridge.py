import json
from datetime import datetime, timezone
from src.api.schemas import AnomalyEvent

# Your knowledge base in Hebrew
RAG_KB = {
    "FRYER": {
        "doc_id": "MCD-FRY-001",
        "title_he": "סתימת פילטר שמן במטגן",
        "summary_he": "זוהתה ירידה ליניארית בטמפרטורת שמן המטגן (LINEAR_DRIFT). דפוס זה מאפיין סתימה הדרגתית של פילטר השמן.",
        "actions_he": [
            "כבה את המטגן ואפשר לשמן להתקרר ל-40°C",
            "נקה את פילטר השמן לפי נוהל QSC-F-04",
            "בדוק את מחליף החום והסר אבנית"
        ]
    },
    "FREEZER": {
        "doc_id": "MCD-FRZ-001",
        "title_he": "בלאי קומפרסור במקפיא",
        "summary_he": "זוהתה אי-יציבות מחזורית בטמפרטורה (CYCLIC_INSTABILITY). מעיד על בלאי בשסתום או דליפת גז.",
        "actions_he": ["בדוק רמות גז קירור", "נקה סנפירי קונדנסר", "בדוק שסתום TXV"]
    },
    "POS": {
        "doc_id": "MCD-POS-001",
        "title_he": "נפילות קישוריות בקופה",
        "summary_he": "זוהו ספייקים של אפס עסקאות (POINT_ANOMALY). מעיד על ניתוק רשת או קריסת תוכנה.",
        "actions_he": ["בדוק נורית LAN/Wi-Fi", "הפעל מחדש את ה-POS מהמתג", "בדוק לוג שגיאות TYPE_10"]
    }
}

def get_rag_recommendation(event: AnomalyEvent):
    """Сборка данных с защитой от ошибок типа устройства."""
    
    # 1. Extract the string value of the type (cleaning from possible Enum objects)
    raw_type = event.device_type
    d_type = raw_type.value if hasattr(raw_type, 'value') else str(raw_type)
    
    # 2. Search in the knowledge base strictly by key
    kb = RAG_KB.get(d_type)
    
    # If the device is not found, create a dynamic placeholder to avoid confusing devices
    if not kb:
        return {
            "alert_id": str(event.id),
            "anomaly_summary_he": f"שגיאת מערכת: לא נמצאו נתונים עבור {d_type}",
            "recommended_actions_he": ["צור קשר עם תמיכת IT"],
            "citations": [],
            "confidence": 0.0,
            "context_summary_en": event.context_summary
        }
    
    return {
        "alert_id": str(event.id),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "store_id": event.store_id,
        "device_type": d_type,
        "anomaly_summary_he": kb["summary_he"],
        "recommended_actions_he": kb["actions_he"],
        "citations": [{"doc_id": kb["doc_id"], "title": kb["title_he"], "relevance_score": 0.97}],
        "confidence": 0.91,
        "context_summary_en": event.context_summary
    }