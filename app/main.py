from typing import List

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.conversation_handler import handle_conversation


# =========================
# FASTAPI APP
# =========================

app = FastAPI(
    title="SHL Assessment Recommendation API"
)


# =========================
# REQUEST SCHEMA
# =========================

class Message(BaseModel):

    role: str = Field(..., min_length=1)

    content: str = Field(...)


class ChatRequest(BaseModel):

    messages: List[Message]


# =========================
# SAFE FALLBACK RESPONSE
# =========================

def safe_error_response():

    return {

        "reply":
            (
                "I encountered an issue while "
                "processing the request. "
                "Please provide more hiring details."
            ),

        "recommendations": [],

        "end_of_conversation": True
    }


# =========================
# HEALTH ENDPOINT
# =========================

@app.get("/health")
def health_check():

    return {
        "status": "ok"
    }


# =========================
# CHAT ENDPOINT
# =========================

@app.post("/chat")
def chat(request: ChatRequest):

    try:

        # =========================
        # VALIDATE EMPTY MESSAGES
        # =========================

        if not request.messages:

            return {

                "reply":
                    (
                        "Could you share the role, "
                        "skills, or hiring requirements "
                        "you want to assess?"
                    ),

                "recommendations": [],

                "end_of_conversation": False
            }

        # =========================
        # CONVERT TO STANDARD DICTS
        # =========================

        messages = []

        for message in request.messages:

            role = message.role.strip().lower()

            content = message.content.strip()

            # Ignore malformed entries
            if not role or not content:

                continue

            # Allow only expected roles
            if role not in ["user", "assistant"]:

                continue

            messages.append({

                "role": role,

                "content": content
            })

        # =========================
        # HANDLE EMPTY CLEANED INPUT
        # =========================

        if not messages:

            return {

                "reply":
                    (
                        "Please provide valid hiring "
                        "requirements or assessment needs."
                    ),

                "recommendations": [],

                "end_of_conversation": False
            }

        # =========================
        # MAIN CONVERSATION HANDLER
        # =========================

        response = handle_conversation(messages)

        # =========================
        # SAFETY VALIDATION
        # =========================

        if not isinstance(response, dict):

            return safe_error_response()

        # Ensure required fields exist
        response.setdefault(
            "reply",
            "Could you provide more hiring details?"
        )

        response.setdefault(
            "recommendations",
            []
        )

        response.setdefault(
            "end_of_conversation",
            False
        )

        # Final schema normalization
        if not isinstance(response["recommendations"], list):

            response["recommendations"] = []

        if not isinstance(response["reply"], str):

            response["reply"] = (
                "Could you clarify your hiring needs?"
            )

        if not isinstance(
            response["end_of_conversation"],
            bool
        ):

            response["end_of_conversation"] = False

        return response

    except Exception as e:

        print("\nCHAT ENDPOINT ERROR:")
        print(e)

        return safe_error_response()