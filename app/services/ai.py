from openai import AsyncOpenAI

from app.config import get_settings


class AIService:
    def __init__(self) -> None:
        settings = get_settings()
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model

    async def _generate(self, system: str, user: str) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            temperature=0.35,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        return response.choices[0].message.content or "I could not generate a response. Please try again."

    async def rewrite_resume(self, resume_text: str) -> str:
        return await self._generate(
            "You are a US career coach and ATS resume specialist. Rewrite resumes with truthful, measurable, keyword-rich bullets. Preserve facts. Use concise US English. Return sections: Professional Summary, Core Skills, Experience Bullets, ATS Notes.",
            resume_text,
        )

    async def tailor_to_job(self, resume_and_job: str) -> str:
        return await self._generate(
            "You tailor resumes to job descriptions for US ATS systems. Identify target keywords, rewrite a summary and bullets, and list gaps to address. Never invent credentials. Return a practical edited version.",
            resume_and_job,
        )

    async def cold_email(self, prompt: str) -> str:
        return await self._generate(
            "You write compliant B2B sales outreach emails. Create concise, personalized cold emails with subject lines, value proposition, proof, CTA, and a polite opt-out. Avoid spammy language.",
            prompt,
        )
