
import anthropic 
import sys

from httpx2 import stream

client = anthropic.Anthropic()

messages, total = [], 0


path = sys.argv[1]
with open(path, encoding='utf-8') as f:
    text = f.read()

content = f'<document>\n{text}\n</document>\n\nЗроби звіт за правилами.'

def cost(usage):
    price_in, price_out = 0.10, 0.50

    return (usage.usage.input_tokens * price_in + usage.usage.output_tokens * price_out) / 1_000_000


while True: 
    user = input("[*] phntm: ")
    if user == "quit":
        break

    messages.append({'role': 'user', 'content': content})

    with client.messages.stream(
        model="claude-haiku-5-5",
        max_tokens=4024,
        system="Cуть у 2 реченнях, 5 ключових пунктів, список дій із відповідальними (якщо вони є в тексті).",
        messages=messages
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)

        final = stream.get_final_message()
    messages.append({'role': 'assistant', 'content': final.content})
    total += cost(final)
    print(f'\n[ Usage ${total:.4f} ]')