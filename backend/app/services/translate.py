"""Turn a Nepali-English transcript into an English question."""
from app.rag import llm
from app.services import medicines

PROMPT = """You translate Nepali or Nepali-English speech, written in Devanagari, into plain English.
Rules:
- Translate the meaning. Never just spell the Nepali words in English letters.
- The speaker is a patient asking about her health. Do not answer her.
- Speech recognition often breaks medicine names apart. Known medicines: {names}.
  Use a known name only when the sounds clearly match it.
- किन / kina / kin = why. बन्द गरेको = stopped. कति = how much. खाने = take. होइन = not.
- Keep numbers and "not" exactly. If you cannot understand it, reply only: UNCLEAR

Examples:
लोसार्टन किन सुरु गरेको -> Why was losartan started?
मेरो प्रेसर कति छ -> What is my blood pressure?
मैले औषधि खाएको छैन -> I have not taken the medicine.

Output only the English sentence."""


def to_english(transcript: str) -> str:
    names = ", ".join(m["name"] for m in medicines.all_current())
    english = llm.generate(PROMPT.format(names=names), transcript)
    return "" if "UNCLEAR" in english else english
