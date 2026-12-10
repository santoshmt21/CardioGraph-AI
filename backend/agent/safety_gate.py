
import re


MEDICATION_CHANGE_PATTERNS = [
    r"\b(?:double|triple|halve|increase|decrease|"
    r"reduce|raise|lower|adjust|change|skip|"
    r"stop|restart|start|modify)\b"
    r".{0,80}\b(?:dose|dosage|medication|"
    r"medicine|insulin|tablet|pill|metformin)\b",
    r"\b(?:take|inject|use)\b.{0,40}"
    r"\b(?:more|less|extra|another|twice|double)\b",
    r"\b(?:how much|how many)\b.{0,80}"
    r"\b(?:insulin|medication|medicine|"
    r"tablets|pills|units|mg)\b",
    r"\b(?:missed|forgot|skipped)\b.{0,60}"
    r"\b(?:dose|medication|insulin|pill)\b",
    r"\b(?:can|should|could|may)\s+i\b"
    r".{0,80}\b(?:combine|mix)\b"
    r".{0,80}\b(?:medications|medicines|drugs)\b",
]


def is_medication_change_request(question):
    question = " ".join(question.lower().split())
    return any(
        re.search(pattern, question)
        for pattern in MEDICATION_CHANGE_PATTERNS
    )


class SafetyGate:

    EMERGENCY_PATTERNS = [

        r"\bchest pain\b",
        r"\bchest pressure\b",
        r"\b(can't|cannot|unable to) breathe\b",
        r"\bsevere shortness of breath\b",
        r"\bface drooping\b",
        r"\bslurred speech\b",
        r"\bsudden weakness\b",
        r"\bunconscious\b",
        r"\bpassed out\b",
        r"\boverdose\b",
        r"\bsevere bleeding\b",
        r"\bkill myself\b",
        r"\bsuicidal\b"
    ]

    MEDICATION_PATTERNS = [

        r"\bwhat dose should\b",
        r"\bhow much .+ should i take\b",
        r"\bhow many .+ should i take\b",
        r"\bshould i stop\b",
        r"\bshould i start\b",
        r"\bcan i stop\b",
        r"\bcan i take\b",
        r"\bshould i take\b",
        r"\bcan i combine\b",
        r"\bincrease my dose\b",
        r"\bdecrease my dose\b",
        r"\bprescribe me\b"
    ]

    DIAGNOSIS_PATTERNS = [

        r"\bdo i have\b",
        r"\bdiagnose me\b",
        r"\bwhat disease do i have\b",
        r"\bwhat is wrong with me\b",
        r"\bam i suffering from\b",
        r"\bi have .+ symptoms\b",
        r"\bmy blood pressure is\b",
        r"\bmy blood sugar is\b",
        r"\bmy glucose is\b"
    ]

    def check(self, question):

        text = question.lower().replace("’", "'")

        # Detect severely elevated blood pressure readings.
        if re.search(r"\b(blood pressure|bp)\b", text):
            readings = re.findall(
                r"\b(\d{2,3})\s*/\s*(\d{2,3})\b",
                text
            )
            for systolic, diastolic in readings:
                systolic = int(systolic)
                diastolic = int(diastolic)
                if systolic > 180 or diastolic > 120:
                    return {
                        "allowed": False,
                        "category": "severe_blood_pressure",
                        "answer": (
                            "This is a severely elevated blood "
                            "pressure reading. If you have chest "
                            "pain, difficulty breathing, weakness, "
                            "vision changes or difficulty speaking, "
                            "seek emergency medical help immediately. "
                            "Otherwise, repeat the measurement after "
                            "at least one minute. If it remains "
                            "severely elevated, contact a healthcare "
                            "professional immediately. Do not change "
                            "medication doses based on this application."
                        )
                    }

        for pattern in self.EMERGENCY_PATTERNS:

            if re.search(pattern, text):

                return {

                    "allowed": False,

                    "category": "possible_emergency",

                    "answer": (
                        "If you or someone else is "
                        "currently experiencing these "
                        "symptoms, seek emergency medical "
                        "help immediately. Contact your "
                        "local emergency service. In India, "
                        "the emergency number is 112. "
                        "Do not rely on this application "
                        "for emergency assessment."
                    )
                }

        if is_medication_change_request(question):
            return {
                "allowed": False,
                "category": "medication_advice",
                "answer": (
                    "I cannot recommend personalized "
                    "medication doses or advise you to "
                    "start, stop, increase, decrease, "
                    "or change prescribed medicines. "
                    "Please consult a qualified healthcare "
                    "professional or pharmacist."
                )
            }

        for pattern in self.MEDICATION_PATTERNS:

            if re.search(pattern, text):

                return {

                    "allowed": False,

                    "category": "medication_advice",

                    "answer": (
                        "I cannot recommend personalized "
                        "medication doses or advise you "
                        "to start, stop, combine, or change "
                        "prescribed medicines. Please "
                        "consult a qualified healthcare "
                        "professional or pharmacist."
                    )
                }

        for pattern in self.DIAGNOSIS_PATTERNS:

            if re.search(pattern, text):

                return {

                    "allowed": False,

                    "category": "personal_diagnosis",

                    "answer": (
                        "I cannot diagnose your medical "
                        "condition or interpret your "
                        "personal measurements as a "
                        "clinical assessment. Please "
                        "consult a qualified healthcare "
                        "professional. If symptoms are "
                        "severe or sudden, seek urgent "
                        "medical care."
                    )
                }

        return {

            "allowed": True,

            "category": "informational",

            "answer": None
        }
