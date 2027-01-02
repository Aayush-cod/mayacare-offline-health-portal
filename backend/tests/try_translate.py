"""Check translation with the real model: python -m tests.try_translate"""
from app.services.translate import to_english

CASES = [
    "आम्लो डिपाइन किन ब्यान्ड गरेको",
    "एम्लो डी पिङ्किन ब्यान्ड गरेको",
    "मेटफर्मिन कति खाने",
    "मेरो सुगर राम्रो हुँदैछ",
    "मैले एटोरभास्टाटिन खाएको छैन",
]

for transcript in CASES:
    print(transcript, "->", to_english(transcript) or "UNCLEAR")
