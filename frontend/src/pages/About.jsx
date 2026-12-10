export default function About() {
  return (
    <div className="space-y-6">
      <header>
        <p className="text-[11px] font-semibold uppercase tracking-[0.2em] text-[#635BFF]">
          System architecture &amp; governance
        </p>
        <h1 className="mt-1 text-3xl font-medium tracking-tight sm:text-5xl">
          About CardioGraph AI
        </h1>
      </header>

      <section className="glass-panel max-w-4xl space-y-7 p-6 sm:p-9">
        <p className="text-base leading-relaxed sm:text-lg">
          A voice-enabled educational research prototype combining semantic retrieval and medical
          knowledge graphs for cardiometabolic medicine.
        </p>

        <div className="grid gap-4 border-t border-gray-200 pt-6 md:grid-cols-2">
          <article className="rounded-2xl border border-gray-200 bg-white p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-[#635BFF]">
              01 / Stack
            </p>
            <h2 className="mt-2 font-semibold">Technology</h2>
            <p className="mt-2 text-sm leading-relaxed text-gray-600">
              React, FastAPI, NetworkX, FAISS, Sentence Transformers, Groq GPT-OSS and Whisper.
            </p>
          </article>

          <article className="rounded-2xl border border-gray-200 bg-white p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-[#635BFF]">
              02 / Corpus
            </p>
            <h2 className="mt-2 font-semibold">Medical evidence</h2>
            <p className="mt-2 text-sm leading-relaxed text-gray-600">
              MedlinePlus and openFDA drug labels. Source-curated graph edges are a limited subset
              of the full extracted graph.
            </p>
          </article>
        </div>

        <article className="rounded-2xl border border-violet-200 bg-violet-50/70 p-5">
          <p className="text-xs font-semibold uppercase tracking-wider">03 / Safety governance</p>
          <h2 className="mt-2 font-semibold">Limitations and privacy</h2>
          <p className="mt-2 text-sm leading-relaxed text-gray-700">
            Not clinically validated. Citations do not guarantee factual accuracy. Do not use for
            diagnosis, treatment decisions, or emergency assessment. Do not submit personal health
            information. Questions and recordings are processed by external AI services. Chat
            history is held in frontend memory.
          </p>
        </article>
      </section>
    </div>
  );
}
