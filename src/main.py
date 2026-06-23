from dotenv import load_dotenv
import os

load_dotenv()

GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def main():
    if not (OPENAI_API_KEY or GOOGLE_API_KEY) and not TAVILY_API_KEY:
        print("Faltan claves API. Copia .env.example a .env y añade tus claves.")
        return

    print("Entorno listo. Aquí puedes usar LangChain o LangGraph.")


if __name__ == "__main__":
    main()
