import anthropic 

client = anthropic.Anthropic()
messages, total = [], 0.0

def cost(usaget):

    price_in, price_out = 2.0, 10.0

    return (usaget.usage.input_tokens * price_in + usaget.usage.output_tokens * price_out) / 1_000_000

def delete_history(messages: list) -> None:
    count = len(messages)
    messages.clear()
    print(f"History deleted successfully ({count} messages).")
    

while True:
    user = input("[*] phntm: ")
    if user == "quit":
        break
    if user == "delete":
        delete_history(messages)
        break

    messages.append({'role': 'user', 'content': user})
    with client.messages.stream(
        model="claude-haiku-5-5",
        max_tokens=2000,
        system="Ти дружній помічник. Відповідай стисло.",
        messages=messages,
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
        final = stream.get_final_message()
    messages.append({'role': 'assistant', 'content': final.content})
    total += cost(final)
    print(f'\n[ Usage ${total:.4f} ]')



