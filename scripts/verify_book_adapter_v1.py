"""Reload the saved Step 4 adapter and reproduce its development evaluation."""
import json
import os
from pathlib import Path

from scripts.train_book_assistant_v1 import sha
from tokipona_torch.training.data import load_dataset
from tokipona_torch.shared.generation import generate_answer
from tokipona_torch.training.pilot import dump, validation_loss


def main():
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    import torch
    from safetensors.torch import load_file
    from tokipona_torch.shared.model import load_adapter
    run = Path('runs/book-assistant-v1-sft-001')
    manifest = json.loads((run/'run.json').read_text(encoding='utf8'))
    provenance = json.loads((run/'provenance.json').read_text(encoding='utf8'))
    config = manifest['config']
    torch.set_num_threads(config['threads'])
    for name, expected in provenance['base_file_sha256'].items():
        if sha(Path(config['model'])/name) != expected:
            raise ValueError('Base checkpoint file changed')
    if sha(config['valid']) != manifest['dataset_sha256']['validation']:
        raise ValueError('Validation dataset changed')
    model, tokenizer = load_adapter(run/'adapter', config['model'], 'cpu')
    model.eval()
    dataset = load_dataset(config['valid'],tokenizer,config['max_length'],'response')
    reloaded_loss = validation_loss(model,dataset)
    comparisons = json.loads((run/'before_after.json').read_text(encoding='utf8'))
    example = next(r for r in comparisons if r['split']=='validation')
    answer = generate_answer(model,tokenizer,example['prompt'],config['max_new_tokens'],return_metadata=True)
    loss_matches = abs(reloaded_loss-manifest['final_validation_loss']) < 1e-6
    generation_matches = answer == example['after_generation']
    weights = load_file(str(run/'adapter/adapter_model.safetensors'))
    b_weights = [v for k,v in weights.items() if 'lora_B' in k]
    result = dict(device='cpu', reloaded_validation_loss=reloaded_loss,
                  recorded_validation_loss=manifest['final_validation_loss'],loss_matches=loss_matches,
                  generation_id=example['id'],generation_matches=generation_matches,
                  generation=answer,final_test_used=False,
                  adapter_tensor_count=len(weights),
                  nonzero_lora_B_tensors=sum(bool(torch.count_nonzero(v)) for v in b_weights),
                  lora_B_tensor_count=len(b_weights),
                  adapter_sha256={p.name:sha(p) for p in (run/'adapter').iterdir() if p.is_file()})
    dump(run/'reload_verification.json',result)
    if not loss_matches or not generation_matches:
        raise ValueError('Reloaded model differs from recorded evaluation')
    print(json.dumps(result,indent=2,ensure_ascii=True))


if __name__=='__main__':
    main()
