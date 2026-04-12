
import mlx_lm
import mlx.core as mx
from mlx_lm import load

model_id = "mlx-community/quantized-gemma-2b-it" 
try:
    model, tokenizer = load(model_id)
    print(f"Model {model_id} loaded successfully")
    messages = [{"role": "user", "content": "Привет! Ты кто?"}]
    prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    response = mlx_lm.generate(model, tokenizer, prompt=prompt, max_tokens=100)
    print(f"Response: {response}")
except Exception as e:
    print(f"Error: {e}")
