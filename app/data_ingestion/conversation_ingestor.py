"""app/data_ingestion/conversation_ingestor.py — Pipeline 3: Historical Conversations."""

import json
from pathlib import Path
from database.controls.vector_store_manager import ChromaDBManager


class ConversationIngestor:
    """Parses conversations.json and loads intent examples into ChromaDB."""

    def __init__(self, vector_manager: ChromaDBManager):
        self.vector_manager = vector_manager
        self._SCENARIO_BEHAVIOURS: dict[str, str] = {
            "ราคาตรงๆ":    "ดึงข้อมูลราคาจาก DB และตอบกลับตรงๆ",
            "อ้างถึง":     "วิเคราะห์บริบทก่อนหน้าเพื่อระบุสินค้า ตรวจสอบสต็อก และคำนวณยอดรวม",
            "กำกวม":       "วิเคราะห์บริบทก่อนหน้าเพื่อระบุสินค้า ตรวจสอบสต็อก และคำนวณยอดรวม",
            "หมดสต็อก":    "แจ้งว่าสินค้าหมด และแนะนำสินค้าทดแทนหรือแจ้งกำหนดเข้าสินค้า",
            "FAQ":         "ดึงข้อมูลจาก Knowledge Base (FAQ) มาตอบ",
            "ไม่มีใน FAQ": "ขออภัยและแจ้งว่าจะโอนสายไปยังพนักงาน (Handoff)",
            "handoff":     "ขออภัยและแจ้งว่าจะโอนสายไปยังพนักงาน (Handoff)",
            "แพทย์":       "แนะนำ Patch test และปฏิเสธการให้คำแนะนำทางการแพทย์ (Medical Disclaimer)",
            "แพ้":         "แนะนำ Patch test และปฏิเสธการให้คำแนะนำทางการแพทย์ (Medical Disclaimer)",
        }

    def _resolve_expected_behaviour(self, scenario: str) -> str:
        for keyword, behaviour in self._SCENARIO_BEHAVIOURS.items():
            if keyword in scenario:
                return behaviour
        return "ตอบกลับตามบริบทและนโยบายร้าน"

    def ingest(self, json_path: str = "data/conversations.json") -> dict:
        print("\n--- Ingesting Historical Conversations ---")
        data          = json.loads(Path(json_path).read_text(encoding="utf-8"))
        conversations = data.get("conversations", [])

        documents: list[str] = []
        metadatas: list[dict] = []
        ids:       list[str]  = []

        for convo in conversations:
            convo_id = str(convo.get("id", "")).strip()
            scenario = str(convo.get("scenario", "")).strip()
            messages = convo.get("messages", [])

            if not messages:
                continue

            # Skip conversations that don't end on a customer turn — an empty
            # final_query would corrupt the embedding.
            if messages[-1]["role"] != "customer":
                print(f"  ⚠ Skipping {convo_id}: last message is not from customer.")
                continue

            final_query  = messages[-1]["text"]
            context_msgs = [
                m["text"] for m in messages[:-1]
                if m["role"] in ("customer", "assistant")
            ]
            context_text = " | ".join(context_msgs)
            embed_text   = (
                f"บริบท: {context_text} | คำถามล่าสุด: {final_query}"
                if context_text
                else final_query
            )

            documents.append(embed_text)
            metadatas.append({
                "convo_id":          convo_id,
                "scenario":          scenario,
                "expected_behavior": self._resolve_expected_behaviour(scenario),
                "type":              "few_shot_example",
            })
            ids.append(convo_id)

        if documents:
            self.vector_manager.convo_collection.upsert(
                documents=documents, metadatas=metadatas, ids=ids
            )

        count = len(documents)
        print(f"  ✅ Ingested {count} conversation scenarios.")
        return {"ingested": count, "source": json_path}
