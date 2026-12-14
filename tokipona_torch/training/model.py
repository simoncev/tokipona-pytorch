"""LoRA setup for supervised training."""
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training


def add_lora(model, args):
    count = model.config.num_hidden_layers
    if args.layers > count:
        raise ValueError(f"--layers cannot exceed the model's {count} layers")
    targets = {name.rsplit('.', 1)[-1] for name, _ in model.named_modules()}
    if not {"q_proj", "v_proj"}.issubset(targets):
        raise ValueError("model does not expose the expected q_proj and v_proj LoRA targets")
    if args.four_bit:
        model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=False)
    config = LoraConfig(
        task_type="CAUSAL_LM", r=args.rank, lora_alpha=args.alpha,
        lora_dropout=0.0, target_modules=["q_proj", "v_proj"],
        layers_pattern="layers", layers_to_transform=list(range(count - args.layers, count)),
    )
    return get_peft_model(model, config)
