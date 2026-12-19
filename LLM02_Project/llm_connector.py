
from transformers import pipeline

# Load the TinyLlama model
# Note: This will download the model weights (approx 2GB) on the first run.
print("Loading TinyLlama model... (This may take a minute)")
generator = pipeline(
    "text-generation",
    model="TinyLlama/TinyLlama-1.1B-Chat-v1.0",
    device_map="auto" # Uses GPU if available in Colab
)

def generate_llm_response(prompt: str) -> str:
    """
    Generates a response using the real TinyLlama model.
    """
    # Create a chat template for TinyLlama
    messages = [
        {"role": "system", "content": "You are a helpful AI assistant."},
        {"role": "user", "content": prompt}
    ]

    # Generate the response
    outputs = generator(messages, max_new_tokens=150, do_sample=True, temperature=0.7)

    # Extract the generated text
    response = outputs[0]['generated_text'][-1]['content']
    return response
