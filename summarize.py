
import anthropic 
import sys

from httpx2 import stream

client = anthropic.Anthropic()

messages, total = [], 0
path = sys.argv[1]



if (len(sys.argv) < 2):
    print('Вкажи файл: python summarize.py report.txt')
    sys.exit(1)
try:
    with open(sys.argv[1], encoding='utf-8') as f:
        text = f.read()
except FileNotFoundError:
    print(f'Файл {sys.argv[1]} не знайдено')
    sys.exit(1)
     

with open(path, encoding='utf-8') as f:
    text = f.read()
content = f'<document>\n{text}\n</document>\n\nЗроби звіт за правилами.'



def cost(message):
    price_in, price_out = 0.10, 0.50

    return (message.usage.input_tokens * price_in + message.usage.output_tokens * price_out) / 1_000_000




messages.append({'role': 'user', 'content': content})
with client.messages.stream(
        model="claude-haiku-5-5",
        max_tokens=4024,
        system="Cуть у 2 реченнях, 5 ключових пунктів, список дій із відповідальними (якщо вони є в тексті).",
        messages=messages
    ) as stream:
        for chunk in stream.text_stream:
            print(chunk, end="", flush=True)

        final = stream.get_final_message()

messages.append({'role': 'assistant', 'content': final.content})
total += cost(final)
print(f'\n[ Usage ${total:.4f} ]')