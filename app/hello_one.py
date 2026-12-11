from anthropic import Anthropic
from anthropic.types import TextBlock, UserMessageParam
from dotenv import load_dotenv


load_dotenv()


client = Anthropic()


response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=16000,
    system="Answer short response easy max two sentences.",
    messages=[
        UserMessageParam(role="user", content="Explain what an API.")
    ],
)


for block in response.content:
    if isinstance(block, TextBlock):
        print(block.text)


print("Input tokens:", response.usage.input_tokens)
print("Output tokens:", response.usage.output_tokens)
