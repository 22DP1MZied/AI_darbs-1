import os
import re
from openai import OpenAI
from dotenv import load_dotenv

# Notīra ekrānu (Windows)
os.system('cls' if os.name == 'nt' else 'clear')

# Ielādē .env failu
load_dotenv()

# Inicializē OpenAI klientu ar Hugging Face API atslēgu
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.environ.get("HUGGINGFACE_API_KEY")
)

# Nolasa tekstu no faila
def read_input(file_path="input.txt"):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"{file_path} does not exist")
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read().strip()
    if not text:
        raise ValueError(f"{file_path} is empty")
    return text

user_text = read_input()
print(f"Teksts no input.txt:\n{user_text}\n")

# Funkcija, lai iegūtu atbildi no modeļa ar drošiem fallbackiem
def get_model_response(prompt, model="MiniMaxAI/MiniMax-M2:novita"):
    print(f"Nosūta pieprasījumu modelim: {model}...")
    try:
        completion = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}]
        )
        msg = completion.choices[0].message

        # Droša teksta ekstrakcija
        if hasattr(msg, "content"):
            text = msg.content
        elif isinstance(msg, dict):
            content = msg.get("content")
            if isinstance(content, dict):
                text = content.get("text") or content.get("content") or ""
            else:
                text = content or ""
        else:
            text = str(completion)

        # Noņem <think>...</think> tagus
        clean_text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
        return clean_text.strip()

    except Exception as e:
        return f"[Kļūda saņemot atbildi no modeļa]: {e}"

# Pamatteksta apstrāde
print("--- MODEĻA ATBILDE ---\n")
response = get_model_response(user_text)
print(response)

# Lietotāja ievads viktorīnai
try:
    num_keywords = int(input("\nCik atslēgvārdus izvadīt par tekstu? "))
    num_questions = int(input("Cik viktorīnas jautājumus ģenerēt? "))
except ValueError:
    print("Lūdzu ievadi skaitļus!")
    exit()

# Ģenerē atslēgvārdus un jautājumus
keywords_prompt = f"Izveido {num_keywords} atslēgvārdus par šo tekstu:\n\n{user_text}"
questions_prompt = f"Izveido {num_questions} viktorīnas jautājumus par šo tekstu:\n\n{user_text}"

keywords = get_model_response(keywords_prompt)
questions = get_model_response(questions_prompt)

# Izvada rezultātus
print("\n--- ĢENERĒTIE ATSLĒGVĀRDI ---\n")
print(keywords)

print("\n--- ĢENERĒTIE VIKTORĪNAS JAUTĀJUMI ---\n")
print(questions)
