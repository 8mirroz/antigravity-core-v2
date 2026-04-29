# Free LLM API Resources (2026-02-27)

This guide summarizes free LLM API providers and trial credit offers based on the community-maintained catalog.

## Source of Truth
- Canonical list: `configs/tooling/free_llm_api_catalog.json`
- Upstream reference: `https://github.com/cheahjs/free-llm-api-resources`

## Usage Goals
1. Track free providers and trial credits.
2. Provide onboarding steps and constraints per provider.
3. Supply a reference for routing and budgeting decisions.

## Recommended Free Stack (Coverage Mode)
1. OpenRouter (gateway): include the full OpenRouter free-model list to maximize coverage.
2. Google AI Studio (direct): documented per-model quotas, strong throughput.
3. Cloudflare Workers AI (direct, optional): always-free neuron budget for lightweight/edge tasks.

## Quality Gate (Coverage Mode)
When coverage is prioritized, quality gate should be enabled to avoid low-quality outputs.
- Config: `configs/tooling/free_model_quality_gate.json`
- Notes: best-of-n with score floor and schema validation

## Standard Onboarding Steps
1. Create account with provider.
2. Obtain API key/token.
3. Confirm rate limits, quotas, and any phone/billing verification.
4. Configure provider credentials in `.env` or secret store.
5. Add provider to routing or gateway strategy if supported.

## Free Providers (Summary)
- OpenRouter: Free tier with daily limits; gateway to many free models.
- Google AI Studio: Limited free requests for Gemini and Gemma variants.
- NVIDIA NIM: Free tier with phone verification.
- Mistral (La Plateforme): Free tier requires opt-in to training data.
- Mistral (Codestral): Free currently, limited by request caps.
- HuggingFace Inference Providers: Small monthly credits, model size constraints.
- Vercel AI Gateway: Gateway with $5 monthly budget.
- Cerebras: Free limits on several large models.
- Groq: Per-model free rate limits.
- Cohere: Free tier with monthly caps.
- GitHub Models: Very restrictive limits depending on Copilot.
- Cloudflare Workers AI: Free neuron budget with a large model list.
- Google Cloud Vertex AI: Free preview limits with strict billing verification.

## Trial Credit Providers (Summary)
- Fireworks, Baseten, Nebius, Novita, AI21, Upstage, NLP Cloud, Alibaba Cloud.
- Modal, Inference.net, Hyperbolic, SambaNova Cloud, Scaleway Generative APIs.

## Integration Notes
1. Use `configs/tooling/model_providers.json` for routing tiers and free model aliasing.
2. Full provider list lives in `configs/tooling/free_llm_api_catalog.json`.
3. Add providers to `gateway_models` only if the gateway integration is active.
4. Prefer free-first routing for DEV and fallback modes.

## Verification Checklist
1. Provider API key is set and validated with a simple prompt.
2. Rate limits are documented and monitored.
3. Routing source matches canonical v4 orchestrator configs.
4. Cost caps are enforced for each provider.
