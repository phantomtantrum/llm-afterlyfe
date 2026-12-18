import anthropic
import csv


client = anthropic.Anthropic()
correct = 0
error = []

with open('tickets.csv', encoding='utf-8') as f:
    rows = list(csv.DictReader(f))

def classify(review, promt):
    msg = client.messages.create(
        model='claude-haiku-5-5',
        max_tokens=500,
        system=promt,
        messages=[{'role': 'user', 'content': f'<review> {review} </review>'}]
    )

    return next(b.text for b in msg.content if b.type == 'text').strip().lower()

promt1 = 'Скажи категорію. Відповідай виключно одним словом із пʼяти: доставка, оплата, сповіщення, адреса або інше. Все залежно від того що написано в файлі.'

for row in rows:
    answer = classify(row['text'], promt1)
    if(answer == row['label']):
        correct += 1
    else:
        error.append((row['text'], row['label'], answer))

print(f'{correct}/{len(rows)}')

for text, expected, answer in error:
    print(f'- {text}\n expected: {expected} | model: {answer}')
