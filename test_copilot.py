from ai.copilot_service import ask_fitflow

history = []

question1 = "How much revenue did my gym make this month?"
answer1 = ask_fitflow(question1, history)

print("AI:", answer1)

history.extend([
    {"role": "user", "text": question1},
    {"role": "model", "text": answer1}
])

question2 = "What about expenses?"
answer2 = ask_fitflow(question2, history)

print("AI:", answer2)