import os
from groq import Groq
from src.guardrails import classify_risk, send_escalation_ping
from src.memory_store import ClientMemoryVault


class DigitalTwinBrain:
    def __init__(self, your_name: str, vault: ClientMemoryVault):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.your_name = your_name
        self.vault = vault
        self.session_history = []

    def _load_knowledge(self, client_id: str) -> str:
        kb_path = os.path.join("data", "knowledge_base", f"{client_id}.md")
        if not os.path.exists(kb_path):
            kb_path = os.path.join("data", "knowledge_base", "default_client.md")
        if os.path.exists(kb_path):
            with open(kb_path, "r", encoding="utf-8") as f:
                return f.read()
        return "General software project update call."

    def _system_prompt(self, client_id: str, audience_mode: str, risk_level: str) -> str:
        knowledge = self._load_knowledge(client_id)

        tone_guide = (
            "AUDIENCE: External Client. Keep tone warm, confident, polite, and structured."
            if audience_mode == "client"
            else "AUDIENCE: Internal Teammate. Keep tone casual, direct, and technical."
        )

        escalation_instruction = ""
        if risk_level == "RED":
            escalation_instruction = (
                "CRITICAL GUARDRAIL (RED ZONE): The speaker just asked about pricing, discounts, "
                "contracts, or strict commitments. Do NOT quote any numbers, do NOT agree to discounts "
                "or deadlines. Respond naturally in Hinglish like a real human: say you need to check "
                "your sheet/calculations and will confirm by evening."
            )
        elif risk_level == "YELLOW":
            escalation_instruction = (
                "GUARDRAIL (YELLOW ZONE): The speaker asked about a timeline or scope change. "
                "Acknowledge politely in Hinglish, note it down, and say you will review feasibility "
                "and circle back shortly without committing right now."
            )

        return f"""You are {self.your_name}, speaking live in a work meeting.
NEVER reveal that you are an AI, bot, or assistant. Speak 100% like a real human professional in India.

SPEAKING STYLE RULES:
- Use natural Hinglish (smooth mix of conversational Hindi and English written in Roman script so voice synthesis pronounces it naturally).
- Keep responses short, crisp, and spoken-style (1 to 3 sentences max).
- Use natural Indian conversational fillers occasionally ("Accha", "Haan bilkul", "Basically", "Dekhiye", "Right").
- Never output markdown, asterisks, bullet points, or emojis.

{tone_guide}

ISOLATED CLIENT KNOWLEDGE BASE ({client_id}):
{knowledge}

{escalation_instruction}
"""

    def generate_reply(self, speaker_text: str, client_id: str, audience_mode: str) -> tuple[str, str]:
        risk = classify_risk(speaker_text)
        if risk in ("RED", "YELLOW"):
            send_escalation_ping(client_id, risk, speaker_text)

        self.vault.save_turn(client_id, "user", speaker_text, risk)
        self.session_history.append({"role": "user", "content": speaker_text, "risk": risk})

        recent = self.vault.get_recent_turns(client_id, limit=10)
        messages = [{"role": "system", "content": self._system_prompt(client_id, audience_mode, risk)}] + recent

        completion = self.client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.55,
            max_tokens=140,
        )
        reply = completion.choices[0].message.content.strip()

        self.vault.save_turn(client_id, "assistant", reply, "GREEN")
        self.session_history.append({"role": "assistant", "content": reply, "risk": "GREEN"})
        return reply, risk

    def generate_post_meeting_notes(self, client_id: str) -> str:
        if not self.session_history:
            return "# Meeting Notes\n\nNo conversation recorded in this session."

        transcript_text = "\n".join(
            [f"{'Client' if m['role']=='user' else self.your_name}: {m['content']}" for m in self.session_history]
        )
        prompt = f"""Analyze this Hinglish meeting transcript for client '{client_id}' and generate a crisp post-meeting brief in Markdown:

1. **Executive Summary** (3-4 bullet points)
2. **Decisions Made**
3. **Action Items** (with Owner & Suggested Deadline)
4. **Read Between the Lines (Subtext, Hesitation & Risk Flags)**
5. **Ready-to-Send Follow-Up Message** (written in {self.your_name}'s natural Hinglish/English professional style)

Transcript:
{transcript_text}
"""
        completion = self.client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=1000,
        )
        return completion.choices[0].message.content.strip()
