param([string]$OutputPath = 'runs/algorithm-all-versions-20261207-001', [switch]$RawChatML)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
if (Test-Path -LiteralPath $OutputPath) { throw 'Comparison path already exists; choose a new path to preserve prior evidence.' }
$models = @('tokipona-base-v1','tokipona-book-v1','tokipona-knowledge-v2','tokipona-keyword-v3',
    'tokipona-second-age-v4','tokipona-algorithms-v5','tokipona-age-algorithms-v6',
    'tokipona-computability-v7','tokipona-algorithmic-math-v8','tokipona-math-thinking-v9',
    'tokipona-operating-system-v10')
$prompt = 'What is algorithm?'
$system = 'Answer questions about programming, computer science and its history accurately. Attribute historical claims to the named source. Do not invent facts, dates, quotations or unsupported attributions.'
$options = @{temperature=0;seed=42;num_ctx=4096;num_predict=256;num_gpu=0;num_thread=4;stop=@('<|im_end|>','<|im_start|>')}
$tags = (Invoke-RestMethod -Uri 'http://localhost:11434/api/tags').models
$configs = @{}
$digests = @{}
foreach ($model in $models) {
    $tag = @($tags | Where-Object { $_.name -eq ($model+':latest') })
    if ($tag.Count -ne 1) { throw "Required model missing: $model" }
    $digests[$model] = $tag[0].digest
    $configs[$model] = Invoke-RestMethod -Uri 'http://localhost:11434/api/show' -Method Post -ContentType 'application/json' -Body (@{model=$model} | ConvertTo-Json)
}
$checks = @{
    same_template = @($models | Where-Object { $configs[$_].template -ne $configs[$models[0]].template }).Count -eq 0
    all_q8_0 = @($models | Where-Object { $configs[$_].details.quantization_level -ne 'Q8_0' }).Count -eq 0
    identical_explicit_system = $true
    fresh_context_per_model = $true
}
$checks.effective_identical_template = $RawChatML.IsPresent -or $checks.same_template
New-Item -ItemType Directory -Path $OutputPath | Out-Null
$protocol = @{prompt=$prompt;system=$system;options=$options;models=$models;model_digests=$digests;
    raw_chatml=$RawChatML.IsPresent;
    settings_checks=$checks;native_configs=$configs;started_utc=[DateTimeOffset]::UtcNow.ToString('o');
    note='One unprefixed question per model, fresh chat with the same explicit system and options; no book title or retrieved text. Native model systems are overridden. No training, export, or model modification.'}
$protocol | ConvertTo-Json -Depth 25 | Set-Content (Join-Path $OutputPath 'protocol.json') -Encoding utf8
$results = @()
foreach ($model in $models) {
    $request = @{model=$model;messages=@(@{role='system';content=$system},@{role='user';content=$prompt});
        stream=$false;options=$options;keep_alive=0}
    $endpoint = 'chat'
    if ($RawChatML) {
        $endpoint = 'generate'
        $request = @{model=$model;prompt="<|im_start|>system`n$system<|im_end|>`n<|im_start|>user`n$prompt<|im_end|>`n<|im_start|>assistant`n";
            raw=$true;stream=$false;options=$options;keep_alive=0}
    }
    $timer = [Diagnostics.Stopwatch]::StartNew()
    try {
        $response = Invoke-RestMethod -Uri ('http://localhost:11434/api/'+$endpoint) -Method Post -ContentType 'application/json' -Body ($request | ConvertTo-Json -Depth 8) -TimeoutSec 180
        $answer = if ($RawChatML) { $response.response } else { $response.message.content }
        if ($response.done -ne $true -or [string]::IsNullOrWhiteSpace($answer)) { throw 'Empty or unfinished response' }
        $results += @{model=$model;request=$request;response=$response;answer=$answer;elapsed_seconds=$timer.Elapsed.TotalSeconds;checked_utc=[DateTimeOffset]::UtcNow.ToString('o')}
        Write-Output ($model + ': ' + $answer)
    } catch {
        $results += @{model=$model;request=$request;error=$_.Exception.Message;elapsed_seconds=$timer.Elapsed.TotalSeconds;checked_utc=[DateTimeOffset]::UtcNow.ToString('o')}
        Write-Output ($model + ': ERROR ' + $_.Exception.Message)
    }
    ConvertTo-Json -InputObject $results -Depth 20 | Set-Content (Join-Path $OutputPath 'results.json') -Encoding utf8
}
$after = (Invoke-RestMethod -Uri 'http://localhost:11434/api/tags').models
$changed = @($models | Where-Object { $name=$_; @($after | Where-Object { $_.name -eq ($name+':latest') -and $_.digest -eq $digests[$name] }).Count -ne 1 })
$errors = @($results | Where-Object { $_.ContainsKey('error') })
@{status=$(if ($errors.Count -eq 0 -and $changed.Count -eq 0) {'completed'} else {'completed_with_errors'});
    utc=[DateTimeOffset]::UtcNow.ToString('o');responses=$results.Count;errors=$errors.Count;models_changed=$changed;
    results_sha256=(Get-FileHash (Join-Path $OutputPath 'results.json') -Algorithm SHA256).Hash.ToLowerInvariant();
    protocol_sha256=(Get-FileHash (Join-Path $OutputPath 'protocol.json') -Algorithm SHA256).Hash.ToLowerInvariant()} |
    ConvertTo-Json -Depth 5 | Set-Content (Join-Path $OutputPath 'completed.json') -Encoding utf8
