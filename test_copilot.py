
from ai.copilot_service import ask_fitflow

if __name__ == "__main__":

    question = input("Ask FitFlow AI: ")

    try:
        answer = ask_fitflow(question)
        print("\nFitFlow AI:")
        print(answer)

    except Exception as error:
        print("\nAI Error:", error)
