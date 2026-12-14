"""Deterministic CPU generation for inference and training comparisons."""
from .messages import chat_messages


def generate_answer(model, tokenizer, messages, max_new_tokens, return_metadata=False):
    import torch
    inputs = tokenizer.apply_chat_template(chat_messages(messages, tokenizer), tokenize=True,
        add_generation_prompt=True, return_dict=True, return_tensors='pt')
    inputs = {key:inputs[key] for key in ('input_ids','attention_mask')}
    if inputs['input_ids'].shape[1]+max_new_tokens > model.config.max_position_embeddings:
        raise ValueError('Generation exceeds model context window')
    model.eval()
    with torch.inference_mode():
        result = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False,
            pad_token_id=tokenizer.pad_token_id, use_cache=True)
    tokens=result[0, inputs['input_ids'].shape[1]:]
    text=tokenizer.decode(tokens,skip_special_tokens=True)
    if return_metadata:
        eos=bool(len(tokens) and tokens[-1].item()==tokenizer.eos_token_id)
        return dict(text=text,generated_tokens=len(tokens),ended_with_eos=eos,
            hit_token_limit=len(tokens)>=max_new_tokens and not eos)
    return text
