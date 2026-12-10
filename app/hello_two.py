import pprint

from anthropic import Anthropic
from anthropic.types import MessageParam
from dotenv import load_dotenv


load_dotenv()


client = Anthropic()


messages: list[MessageParam] = [
    {"role": "user", "content": "Hello, I am Oleg."},
    {"role": "assistant", "content": "Hello Oleg."},
    {"role": "user", "content": "What is my name?."},
]


response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=16000,
    messages=messages,
)


for block in response.content:
    if block.type == "text":
        print(block.text)


print("Input tokens:", response.usage.input_tokens)
print("Output tokens:", response.usage.output_tokens)


for block in response.content:
    print(block)
