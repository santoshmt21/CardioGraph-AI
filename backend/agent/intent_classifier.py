import re
from datetime import datetime, timezone, timedelta


class IntentClassifier:

    MEDICAL_PATTERN = re.compile(
        r"\b(?:"
        r"diabet\w*|hypertension|hypotension|"
        r"blood pressure|blood sugar|glucose|"
        r"insulin|hba1c|a1c|egfr|"
        r"kidney|renal|ckd|nephropathy|"
        r"heart|cardiac|cardiovascular|"
        r"cardiometabolic|coronary|"
        r"atrial fibrillation|arrhythmia|"
        r"obesity|overweight|cholesterol|"
        r"stroke|atherosclerosis|"
        r"metformin|medication|medicine|"
        r"drug|dosage|symptom\w*|"
        r"disease\w*|diagnos\w*|"
        r"treatment|health|medical|"
        r"nutrition|diet|exercise|"
        r"fatigue|thirst|urination|"
        r"breathing|pain|infection|"
        r"bp|t2dm|afib|cad|hf"
        r")\b",
        re.IGNORECASE
    )

    def classify(self, question):

        text = question.lower().strip()

        text = text.replace("\u2019", "'")

        text = re.sub(r"[?!.,]+$", "", text)

        text = " ".join(text.split())

        # Greetings
        if re.fullmatch(
            r"(hi|hello|hey|hii|hiii|"
            r"good morning|good afternoon|"
            r"good evening|how are you|"
            r"hi how are you|hello how are you)",
            text
        ):
            return "greeting"

        # Gratitude
        if re.fullmatch(
            r"(thanks|thank you|thank you so much|"
            r"okay thanks|great thanks)",
            text
        ):
            return "gratitude"

        # Date
        if re.fullmatch(
            r"(what is today'?s date|"
            r"what'?s today'?s date|"
            r"what is the date today|"
            r"what is the current date|"
            r"today'?s date|current date|"
            r"tell me today'?s date|"
            r"what day is it today|"
            r"what day is today)",
            text
        ):
            return "date"

        # Time
        if re.fullmatch(
            r"(what is the time|"
            r"what time is it|"
            r"what is the current time|"
            r"current time|time now|"
            r"what'?s the time|"
            r"what time is it now)",
            text
        ):
            return "time"

        # Assistant identity
        if re.fullmatch(
            r"(who are you|what are you|"
            r"what is your name|"
            r"introduce yourself|"
            r"what is cardiograph ai|"
            r"who created you|"
            r"who developed you)",
            text
        ):
            return "identity"

        # Capabilities
        if re.fullmatch(
            r"(what can you do|"
            r"how can you help me|"
            r"what are your capabilities|"
            r"help|what can i ask you)",
            text
        ):
            return "capabilities"

        # Medical domain takes priority.
        if self.MEDICAL_PATTERN.search(text):
            return "medical"

        # Clearly unrelated topics
        out_of_domain_pattern = (
            r"\b(?:"
            r"marvel|avengers|doomsday|"
            r"movie|movies|cinema|film|"
            r"box office|release date|"
            r"iron man|spiderman|"
            r"cricket|football|ipl|"
            r"prime minister|president|"
            r"capital city|geography|"
            r"python program|javascript|"
            r"programming|coding|"
            r"stock market|cryptocurrency"
            r")\b"
        )
        if re.search(out_of_domain_pattern, text):
            return "out_of_domain"

        # Unfamiliar questions go to LLM classifier
        return "unknown"

    def respond(self, intent):

        # Default timezone: Indian Standard Time
        ist = timezone(
            timedelta(hours=5, minutes=30)
        )

        now = datetime.now(ist)

        responses = {
            "greeting": (
                "Hello! I am CardioGraph AI, your "
                "AI-powered cardiometabolic medical "
                "information assistant. How can I "
                "help you today?"
            ),

            "gratitude": (
                "You're welcome! Feel free to ask "
                "me more questions about "
                "cardiometabolic health."
            ),

            "identity": (
                "I am CardioGraph AI, a Generative AI "
                "research prototype developed by "
                "Santosh Talekattu. I combine Large "
                "Language Models, Vector RAG, "
                "GraphRAG and voice interaction "
                "to provide source-grounded "
                "medical information."
            ),

            "capabilities": (
                "I can help you understand type 2 "
                "diabetes, hypertension, chronic "
                "kidney disease, heart failure, "
                "atrial fibrillation, obesity and "
                "coronary artery disease. I can "
                "retrieve medical evidence, explain "
                "relationships and provide voice "
                "interaction. I cannot diagnose "
                "conditions or prescribe medicines."
            ),

            "date": (
                f"Today's date in India is "
                f"{now.strftime('%A, %d %B %Y')}."
            ),

            "time": (
                f"The current time in India is "
                f"{now.strftime('%I:%M %p')} IST."
            ),

            "out_of_domain": (
                "I am a specialized AI assistant "
                "for cardiometabolic medicine. "
                "I can help with medical information "
                "about diabetes, hypertension, "
                "heart disease, kidney disease "
                "and related health topics. "
                "Please ask me a relevant question."
            )
        }

        return responses.get(
            intent,
            responses["out_of_domain"]
        )