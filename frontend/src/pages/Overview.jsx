import { ArrowUpRight, Activity, Network, Mic, Database } from "lucide-react";
import { Link } from "react-router-dom";

import DnaHelix from "../DnaHelix";

const capabilities = [
  {
    number: "01",
    category: "Voice & text",
    title: "Voice-enabled AI assistant",
    description:
      "Ask educational cardiometabolic questions, review evidence, and explore retrieved graph relationships.",
    label: "Launch",
    to: "/chat",
  },
  {
    number: "02",
    category: "Ontology",
    title: "Interactive knowledge graph",
    description:
      "Explore source-curated biomedical entities and the relationships that connect them.",
    label: "Explore",
    to: "/graph",
  },
  {
    number: "03",
    category: "Validation",
    title: "Retrieval evaluation",
    description:
      "Review the evaluation status for vector, graph, hybrid, and automatic retrieval modes.",
    label: "Evaluate",
    to: "/evaluation",
  },
];

const metrics = [
  { value: "59", label: "Medical documents", detail: "MedlinePlus & openFDA" },
  { value: "184", label: "Graph entities", detail: "6 biomedical classes" },
  { value: "212", label: "Relationships", detail: "17 source-curated" },
  { value: "421", label: "Vector chunks", detail: "384 dimensions" },
];

export default function Overview() {
  return (
    <div className="-mx-4 -mt-8 sm:-mx-8 lg:-mx-12">
      <section className="relative overflow-hidden border-b border-gray-200 bg-[#FAFAFB]">
        <div className="pointer-events-none absolute -right-20 top-8 h-[32rem] w-[32rem] rounded-full bg-violet-100/70 blur-3xl" />
        <div className="relative mx-auto grid max-w-[1440px] items-center gap-4 px-6 py-12 sm:px-12 sm:py-16 lg:grid-cols-[1.2fr_0.8fr] lg:gap-8 lg:py-20">
          <div className="relative z-10">
            <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-violet-200 bg-white px-3.5 py-1 text-[10px] font-semibold uppercase tracking-[0.2em] text-indigo-600">
              <span className="h-2 w-2 rounded-full bg-[#635BFF]" />
              Purpose of CardioGraph AI
            </div>
            <h1 className="max-w-4xl text-4xl font-medium leading-[1.06] tracking-[-0.04em] sm:text-6xl lg:text-7xl">
              Detailed diagnostic
              <br />
              <span className="font-light text-gray-400">insight of</span> cardiometabolic
              <br />
              know<span className="text-[#635BFF]">ledge</span>
            </h1>
            <p className="mt-7 max-w-2xl text-base leading-relaxed text-gray-500 sm:text-lg">
              Voice-enabled GraphRAG combining semantic vector retrieval and curated medical
              knowledge graphs across clinical documents and biomedical entities.
            </p>
            <div className="mt-9 flex flex-wrap gap-3">
              <Link
                to="/chat"
                className="inline-flex items-center gap-2 rounded-full bg-[#111318] px-7 py-3.5 text-xs font-semibold uppercase tracking-[0.14em] text-white shadow-lg shadow-violet-500/15 transition hover:bg-[#635BFF]"
              >
                Launch AI assistant <ArrowUpRight size={16} />
              </Link>
              <Link
                to="/graph"
                className="rounded-full border border-gray-300 bg-white px-7 py-3.5 text-xs font-semibold uppercase tracking-[0.14em] transition hover:border-[#635BFF] hover:bg-violet-50"
              >
                Explore knowledge graph
              </Link>
            </div>
          </div>
          <div className="relative z-10 h-[360px] min-w-0 sm:h-[440px] lg:h-[460px] xl:h-[500px]">
            <DnaHelix minimal />
          </div>
        </div>
        <div className="border-t border-gray-200 bg-white px-6 py-6 sm:px-12">
          <div className="mx-auto grid max-w-[1440px] gap-3 md:grid-cols-[0.4fr_1fr_2fr] md:items-center">
            <span className="text-4xl font-light">01</span>
            <div>
              <p className="text-[10px] uppercase tracking-widest text-gray-400">
                Hybrid retrieval engine
              </p>
              <h2 className="mt-1 font-medium">
                Semantic FAISS + NetworkX cardiometabolic graph
              </h2>
            </div>
            <p className="text-sm leading-relaxed text-gray-500">
              Trace medical evidence through semantic search and curated biomedical relationships.
              Groq-powered language and speech models support the research workflow.
            </p>
          </div>
        </div>
      </section>

      <div className="overflow-hidden border-b border-gray-200 bg-[#FAFAFB] py-6">
        <div className="flex min-w-max items-center gap-8 whitespace-nowrap text-3xl font-light uppercase tracking-tight sm:text-5xl">
          <span>CARDIOMETABOLIC PRECISION</span>
          <span className="text-[#8B7CFF]">® /</span>
          <span className="text-gray-300">CLINICAL GRAPH INSIGHT</span>
          <span className="text-[#8B7CFF]">® /</span>
          <span>VOICE-ENABLED GRAPHRAG</span>
          <span className="text-[#8B7CFF]">® /</span>
          <span className="text-gray-300">BIOMEDICAL ONTOLOGY</span>
        </div>
      </div>

      <section className="mx-auto grid max-w-[1440px] gap-12 px-6 py-16 sm:px-12 sm:py-20 lg:grid-cols-12 lg:items-center">
        <div className="lg:col-span-7">
          <h2 className="text-3xl font-normal leading-tight tracking-tight sm:text-5xl">
            Our mission is to unravel the intricacies of{" "}
            <span className="font-light text-gray-400">cardiometabolic pathways,</span> providing
            you with the{" "}
            <span className="font-light text-gray-400">most traceable insights.</span>
          </h2>
          <div className="mt-10 grid grid-cols-2 gap-6 border-t border-gray-200 pt-6 sm:grid-cols-4">
            {metrics.map((metric) => (
              <div key={metric.label}>
                <p className="text-4xl font-medium tracking-tight sm:text-5xl">{metric.value}</p>
                <p className="mt-2 text-xs font-medium text-gray-700">{metric.label}</p>
                <p className="mt-0.5 text-[11px] text-gray-400">{metric.detail}</p>
              </div>
            ))}
          </div>
        </div>
        <div className="flex justify-center lg:col-span-5">
          <div className="relative flex aspect-square w-full max-w-[360px] items-center justify-center rounded-full border border-gray-200 bg-gradient-to-b from-gray-50 to-white p-7">
            <div className="relative flex h-full w-full items-center justify-center rounded-full border border-violet-200 p-7">
              <div className="flex h-full w-full flex-col items-center justify-center rounded-full border border-dashed border-violet-300 bg-white p-6 text-center">
                <Activity className="mb-3 text-[#635BFF]" size={22} />
                <span className="text-[10px] font-semibold uppercase tracking-[0.2em] text-[#635BFF]">
                  GraphRAG pipeline
                </span>
                <span className="mt-1 text-lg font-semibold">Auto-routing</span>
                <span className="mt-1 text-xs text-gray-500">Vector + graph fusion</span>
              </div>
              <span className="absolute -top-3 rounded-full border border-gray-200 bg-white px-3 py-1 text-[11px]">
                <Mic className="mr-1 inline text-violet-500" size={12} /> Whisper
              </span>
              <span className="absolute -right-5 rounded-full border border-gray-200 bg-white px-3 py-1 text-[11px]">
                <Database className="mr-1 inline text-indigo-500" size={12} /> FAISS
              </span>
              <span className="absolute -bottom-3 rounded-full border border-gray-200 bg-white px-3 py-1 text-[11px]">
                <Network className="mr-1 inline text-emerald-500" size={12} /> NetworkX
              </span>
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-[1440px] px-6 py-10 sm:px-12 sm:py-16">
        <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
          <div>
            <p className="text-xs uppercase tracking-[0.18em] text-gray-400">
              Your research, our architecture
            </p>
            <h2 className="mt-2 text-4xl font-medium tracking-tight sm:text-5xl">
              Core capabilities
            </h2>
          </div>
          <Link
            to="/dashboard"
            className="rounded-full border border-gray-300 px-5 py-2.5 text-xs font-semibold uppercase tracking-wider transition hover:bg-[#111318] hover:text-white"
          >
            Open full dashboard →
          </Link>
        </div>
        <div className="grid gap-5 md:grid-cols-3">
          {capabilities.map((item) => (
            <Link
              key={item.number}
              to={item.to}
              className="group flex min-h-72 flex-col justify-between rounded-3xl border border-gray-200 bg-[#F6F7F9] p-7 transition hover:-translate-y-1 hover:border-violet-300 hover:bg-violet-50"
            >
              <div className="flex items-center justify-between">
                <span className="rounded-full border border-gray-300 bg-white px-3 py-1 text-[11px]">
                  {item.category}
                </span>
                <span className="flex h-10 w-10 items-center justify-center rounded-full border border-gray-300 bg-white transition group-hover:bg-[#111318] group-hover:text-white">
                  <ArrowUpRight size={16} />
                </span>
              </div>
              <div className="my-6">
                <h3 className="text-xl font-medium">{item.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-gray-500">{item.description}</p>
              </div>
              <div className="flex items-end justify-between border-t border-gray-200 pt-4">
                <span className="text-5xl font-light">{item.number}</span>
                <span className="rounded-full border border-gray-200 bg-white px-3 py-1.5 text-[11px] font-semibold uppercase">
                  {item.label} →
                </span>
              </div>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
