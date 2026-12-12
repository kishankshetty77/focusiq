import os
from groq import Groq
from dotenv import load_dotenv
from storage import load_tasks

load_dotenv()

def get_ai_advice(energy="medium"):
    tasks = [t for t in load_tasks() if not t.done]
    if not tasks:
        return "No open tasks. Add some tasks first."

    task_list = "\n".join([f"{i+1}. {t.name} (Deadline: {t.deadline}, Estimate: {t.estimate} mins, Tags: {t.tags})" 
                           for i, t in enumerate(tasks)])

    prompt = f"""Here are my current tasks:
{task_list}

{task_list}

My energy level right now: {energy}. If low, put short or easier tasks first. If high, start with the hardest important task.

Respond in this exact format, plain text only, no markdown:

DO FIRST: [task name]
WHY: [one sentence reason]

TASK ORDER:
1. [task] - [reason]
2. [task] - [reason]

TOP TIP: [one practical tip]"""

    try:
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))

        response = client.chat.completions.create(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        return response.choices[0].message.content or "The AI returned an empty response. Please try again."
    except Exception as e:
        print(f"AI advice failed: {e}")  # still appears in Render logs
        return "AI advisor is temporarily unavailable. Please try again in a minute."