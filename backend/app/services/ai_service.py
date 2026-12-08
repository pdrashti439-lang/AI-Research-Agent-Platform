
import ollama


MODEL_NAME = "gemma3:1b"


def generate_ai_response(prompt: str) -> str:
    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    prompt_lower = prompt.lower()

    if "research mode:\ndeep" in prompt_lower:
        output_limit = 2600
    else:
        output_limit = 1700

    try:
        response = ollama.chat(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            options={
                "temperature": 0.2,
                "num_predict": output_limit,
                "num_ctx": 4096
            },
            keep_alive="10m"
        )

        content = response["message"]["content"].strip()

        if not content:
            raise RuntimeError("The AI returned an empty response.")

        return content

    except Exception as error:
        raise RuntimeError(
            f"AI model generation failed: {error}"
        ) from error
