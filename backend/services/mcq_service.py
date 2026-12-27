from typing import List, Dict
from groq import Groq
from config import get_settings
import json
import re

settings = get_settings()

class MCQService:
    """MCQ generator using FREE Groq Llama 3 API."""

    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY) if settings.GROQ_API_KEY else None
        self.model = settings.GROQ_MODEL

    def local_questions(self, content, count):
        """Make cloze questions from terms occurring in the uploaded text."""
        from random import SystemRandom
        rng = SystemRandom()
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+",content) if len(s.strip()) >= 25]
        words = list(dict.fromkeys(re.findall(r"\b[a-z]{5,}\b", content.lower())))
        questions = []
        for sentence in sentences:
            candidates = sorted(set(re.findall(r"\b[a-z]{5,}\b", sentence.lower())),key=lambda t:(-len(t),t))
            if len(words)<4 or not candidates: continue
            word = candidates[0]
            choices = [word] + rng.sample([k for k in words if k != word],3)
            rng.shuffle(choices)
            questions.append(dict(question="Complete the line from your notes. " + re.sub(r"\b"+word+r"\b","_____",sentence,flags=re.I),
                options=dict(zip("ABCD",choices)),correct_answer="ABCD"[choices.index(word)],explanation=sentence))
            if len(questions)>=count: break
        if not questions: raise ValueError("Upload longer text to create questions.")
        return questions

    def generate_mcqs(self, content: str, num_questions: int = 5, difficulty: str = "medium") -> List[Dict]:
        if self.client is None:
            return self.local_questions(content, num_questions)
        prompt = f"""
Generate {num_questions} MCQs (difficulty: {difficulty}) from the following content.

Return ONLY a JSON array like:

[
  {{
    "question": "...",
    "options": {{
      "A": "...",
      "B": "...",
      "C": "...",
      "D": "..."
    }},
    "correct_answer": "A",
    "explanation": "..."
  }}
]

CONTENT:
{content}
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.4,
                max_tokens=2048
            )

            reply = response.choices[0].message.content.strip()

            # Remove ``` fences
            if reply.startswith("```"):
                reply = "\n".join(reply.split("\n")[1:-1]).strip()

            # ---- JSON EXTRACTION FIX ----
            match = re.search(r"\[\s*{.*}\s*\]", reply, flags=re.DOTALL)
            if not match:

                raise ValueError("Could not extract JSON array from model output.")

            json_text = match.group(0)
            return json.loads(json_text)

        except Exception as e:

            raise

    def generate_mcqs_from_chunks(self, chunks: List[str], num_questions: int = 10, difficulty: str = "medium") -> List[Dict]:
        combined = "\n\n---\n\n".join(chunks)
        combined = combined[:15000]
        return self.generate_mcqs(combined, num_questions, difficulty)

    def validate_mcq(self, mcq: Dict) -> bool:
        required = ["question", "options", "correct_answer", "explanation"]
        if not all(r in mcq for r in required):
            return False
        return all(o in mcq["options"] for o in ["A", "B", "C", "D"])
