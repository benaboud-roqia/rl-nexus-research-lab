"""NEXA research assistant. API keys never leave the backend."""

from __future__ import annotations

import json
from typing import Any

import httpx

from .config import settings
from .results import catalog

SYSTEM = """You are NEXA, the research assistant of RL Nexus, an interactive laboratory by Roqia Benaboud.
Answer in the user's language (English, French or Arabic).
Use only verified experimental facts provided in CONTEXT. If a number is not in CONTEXT, say it has not been measured.
Distinguish observable outputs from internal model reasoning.
Do not make clinical, diagnostic or production-security claims.
Educational simulations only. Energy units are abstract. NeuroGlove signals are synthetic and not EMG.
Never declare an algorithm the winner without the reported means and variability.
"""


def knowledge() -> str:
    data = catalog()
    return json.dumps(data, indent=2)[:12000]


LOCAL_FAQ = {
    "en": {
        "grpo": "GRPO samples a group of answers for the same prompt and normalizes rewards inside that group. In this lab the reward is 1 for the larger digit and 0 otherwise. It is not a proof of general reasoning.",
        "ppo": "PPO maximises a clipped surrogate objective so each update stays close to the previous policy. Here the clip interval is [0.8, 1.2] with a categorical KL penalty of 0.02.",
        "dqn": "DQN learns action values with a replay buffer and a target network. Double DQN selects the next action with the online network and evaluates it with the target network.",
        "sac": "SAC is an off-policy actor-critic that maximises reward plus entropy. In the energy task it outputs a continuous transmission power.",
        "iql": "Independent Q-learning lets each dispatch worker update its own table from the shared reward. There is no explicit communication channel.",
        "reward": "Each project defines its own reward. Do not compare raw returns across tasks; the scales differ.",
        "train": "Training runs the original Python algorithms on CPU and streams measured metrics. The laboratories step the original Gymnasium and dispatch environments.",
    },
    "fr": {
        "grpo": "GRPO échantillonne un groupe de réponses pour la même invite et normalise les récompenses dans ce groupe. Ici, la récompense vaut 1 si le chiffre le plus grand est produit, sinon 0.",
        "ppo": "PPO maximise un objectif de substitution écrêté afin que chaque mise à jour reste proche de la politique précédente. L'intervalle utilisé est [0,8 ; 1,2] avec une pénalité KL de 0,02.",
        "dqn": "DQN apprend des valeurs d'action avec un tampon de rejeu et un réseau cible. Double DQN sépare la sélection et l'évaluation de l'action suivante.",
        "sac": "SAC est un acteur-critique hors politique qui maximise la récompense plus l'entropie. Dans la tâche énergie, il produit une puissance d'émission continue.",
        "iql": "L'apprentissage Q indépendant permet à chaque agent de mettre à jour sa propre table à partir de la récompense partagée.",
        "reward": "Chaque projet a sa propre récompense. Ne comparez pas les retours bruts entre tâches.",
        "train": "L'entraînement exécute les algorithmes Python d'origine sur CPU et diffuse les métriques mesurées. Les laboratoires font avancer les environnements Gymnasium et de dispatch d'origine.",
    },
    "ar": {
        "grpo": "تقوم GRPO بأخذ مجموعة إجابات لنفس السؤال ثم تطبيع المكافآت داخل المجموعة. المكافأة هنا 1 إذا كان الناتج هو الرقم الأكبر وإلا 0.",
        "ppo": "تحسّن PPO هدفا بديلا مقصوصا حتى تبقى كل خطوة قريبة من السياسة السابقة. مجال القص هنا [0.8، 1.2] مع عقوبة KL مقدارها 0.02.",
        "dqn": "تتعلم DQN قيم الأفعال باستخدام مخزن إعادة التشغيل وشبكة هدف. أما Double DQN فتفصل اختيار الفعل عن تقييمه.",
        "sac": "SAC ناقد-ممثل خارج السياسة يعظّم المكافأة والإنتروبيا. في مهمة الطاقة ينتج قدرة إرسال مستمرة.",
        "iql": "يتيح التعلم Q المستقل لكل عامل تحديث جدوله الخاص انطلاقا من المكافأة المشتركة.",
        "reward": "لكل مشروع دالة مكافأة خاصة. لا تقارن العوائد الخام بين المهام.",
        "train": "التدريب يشغّل خوارزميات بايثون الأصلية على المعالج ويبث المقاييس المقاسة. المختبرات تستخدم بيئات التجربة الأصلية.",
    },
}


def _local_answer(message: str, language: str) -> str:
    lang = language if language in LOCAL_FAQ else "en"
    text = message.lower()
    faq = LOCAL_FAQ[lang]
    for key, answer in faq.items():
        if key in text:
            return answer + "\n\n" + _results_blurb(lang)
    if any(w in text for w in ["result", "résultat", "نتيجة", "accuracy", "reward", "return"]):
        return _results_blurb(lang)
    intros = {
        "en": "I can explain GRPO, PPO, DQN, Double DQN, SAC and independent Q-learning, interpret the saved benchmark tables, and suggest follow-up experiments. Ask about a specific lab or metric.",
        "fr": "Je peux expliquer GRPO, PPO, DQN, Double DQN, SAC et l'apprentissage Q indépendant, interpréter les tableaux de référence et proposer d'autres expériences.",
        "ar": "يمكنني شرح الخوارزميات وتفسير جداول النتائج المحفوظة واقتراح تجارب إضافية. اسأل عن مختبر أو مقياس محدد.",
    }
    return intros[lang] + "\n\n" + _results_blurb(lang)


def _results_blurb(lang: str) -> str:
    cat = catalog()
    iomt = cat["iomt"]["methods"]["DQN"]["false_alarms"]["mean"]
    glove = cat["glove"]["methods"]["DQN"]["samples"]["mean"]
    agents = cat["agents"]["methods"]["IQL"]["lost"]["mean"]
    energy = cat["energy"]["methods"]["SAC"]["energy"]["mean"]
    tiny = cat["reasoning-tiny"]["methods"]["GRPO"]["test_accuracy"]["mean"]
    distil = cat["reasoning-distilgpt2"]["methods"]["GRPO"]["test_accuracy"]["mean"]
    if lang == "fr":
        return (
            f"Faits mesurés (moyenne sur 3 graines) : IoMT DQN fausses alarmes {iomt:.3f} ; "
            f"NeuroGlove DQN échantillons {glove:.3f} ; agents IQL tâches perdues {agents:.3f} ; "
            f"SAC énergie {energy:.3f} (unités abstraites) ; Tiny GRPO test {tiny:.3f} ; "
            f"DistilGPT-2 GRPO test {distil:.3f}. Le résultat DistilGPT-2 est négatif dans ce protocole."
        )
    if lang == "ar":
        return (
            f"نتائج مقاسة على ثلاث بذور: إنذارات IoMT الكاذبة لـ DQN = {iomt:.3f}؛ "
            f"عينات القفاز = {glove:.3f}؛ المهام الضائعة = {agents:.3f}؛ "
            f"طاقة SAC = {energy:.3f} (وحدات مجردة)؛ دقة النموذج الصغير = {tiny:.3f}؛ "
            f"دقة DistilGPT-2 = {distil:.3f}."
        )
    return (
        f"Measured means over seeds 7/42/91: IoMT DQN false alarms {iomt:.3f}; "
        f"NeuroGlove DQN samples {glove:.3f}; IQL lost jobs {agents:.3f}; "
        f"SAC energy {energy:.3f} abstract units; tiny GRPO test accuracy {tiny:.3f}; "
        f"DistilGPT-2 GRPO test accuracy {distil:.3f}. The DistilGPT-2 RL outcome is negative under this protocol."
    )


async def chat(message: str, language: str = "en", history: list[dict] | None = None) -> dict[str, Any]:
    provider = settings.nexa_provider.lower()
    context = knowledge()
    if provider == "ollama":
        try:
            async with httpx.AsyncClient(timeout=60) as client:
                r = await client.post(
                    f"{settings.ollama_base_url}/api/chat",
                    json={
                        "model": settings.ollama_model,
                        "stream": False,
                        "messages": [
                            {"role": "system", "content": SYSTEM + "\nCONTEXT:\n" + context},
                            *(history or []),
                            {"role": "user", "content": message},
                        ],
                    },
                )
                r.raise_for_status()
                text = r.json()["message"]["content"]
                return {"provider": "ollama", "language": language, "answer": text}
        except Exception as exc:
            return {
                "provider": "local-fallback",
                "language": language,
                "answer": _local_answer(message, language),
                "warning": f"Ollama unavailable: {exc}",
            }
    if provider == "openai" and settings.openai_api_key:
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(
                f"{settings.openai_base_url}/chat/completions",
                headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                json={
                    "model": settings.openai_model,
                    "messages": [
                        {"role": "system", "content": SYSTEM + "\nCONTEXT:\n" + context},
                        *(history or []),
                        {"role": "user", "content": message},
                    ],
                },
            )
            r.raise_for_status()
            text = r.json()["choices"][0]["message"]["content"]
            return {"provider": "openai", "language": language, "answer": text}
    if provider == "anthropic" and settings.anthropic_api_key:
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": settings.anthropic_api_key,
                    "anthropic-version": "2023-06-01",
                },
                json={
                    "model": settings.anthropic_model,
                    "max_tokens": 800,
                    "system": SYSTEM + "\nCONTEXT:\n" + context,
                    "messages": [{"role": "user", "content": message}],
                },
            )
            r.raise_for_status()
            text = r.json()["content"][0]["text"]
            return {"provider": "anthropic", "language": language, "answer": text}
    return {
        "provider": "local",
        "language": language,
        "answer": _local_answer(message, language),
    }
