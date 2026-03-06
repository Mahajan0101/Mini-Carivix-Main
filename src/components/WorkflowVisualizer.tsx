import { Upload, Mic, Sparkles, BarChart3, ArrowRight } from 'lucide-react';

export default function WorkflowVisualizer() {
    const steps = [
        { title: 'Connect Data', icon: Upload, color: 'from-blue-500/20 to-blue-500/0', accent: 'text-blue-500', desc: 'Securely upload CSV/Excel or connect via API gateway.' },
        { title: 'Natural Query', icon: Mic, color: 'from-purple-500/20 to-purple-500/0', accent: 'text-purple-500', desc: 'Ask complex analytical questions in plain English or voice.' },
        { title: 'AI Extraction', icon: Sparkles, color: 'from-amber-500/20 to-amber-500/0', accent: 'text-amber-500', desc: 'GPT-4 analyzes context and predicts relevant chart types.' },
        { title: 'Visual Insights', icon: BarChart3, color: 'from-emerald-500/20 to-emerald-500/0', accent: 'text-emerald-500', desc: 'Get interactive visualizations with executive summaries.' },
    ];

    return (
        <section className="py-24 px-6 max-w-7xl mx-auto relative overflow-hidden group">
            <div className="absolute top-1/2 left-0 w-full h-px bg-gradient-to-r from-transparent via-[#14b8a6]/20 to-transparent hidden md:block -translate-y-12"></div>

            <div className="flex flex-col md:flex-row gap-12 relative z-10">
                {steps.map((step, idx) => {
                    const Icon = step.icon;
                    return (
                        <div key={idx} className="flex-1 flex flex-col items-center text-center group/item hover:translate-y-[-8px] transition-all">
                            {/* Step Number Badge */}
                            <div className="mb-6 px-4 py-1.5 bg-[var(--bg-secondary)] border border-[var(--border-color)] rounded-full text-[10px] font-black uppercase tracking-widest text-[#14b8a6] shadow-sm">
                                Phase 0{idx + 1}
                            </div>

                            {/* Visual Unit */}
                            <div className={`w-28 h-28 rounded-[2.5rem] bg-gradient-to-b ${step.color} border border-[var(--border-color)] flex items-center justify-center mb-8 shadow-xl shadow-black/5 relative`}>
                                <div className="absolute inset-0 bg-grid-pattern opacity-10 rounded-[2.5rem]"></div>
                                <Icon className={`w-12 h-12 ${step.accent} relative z-10`} />
                            </div>

                            {/* Text Info */}
                            <h3 className="text-xl font-black text-[var(--text-primary)] mb-3 tracking-tight">
                                {step.title}
                            </h3>
                            <p className="text-sm text-[var(--text-secondary)] leading-relaxed font-light px-4">
                                {step.desc}
                            </p>

                            {/* Separator for desktop */}
                            {idx < steps.length - 1 && (
                                <div className="hidden md:flex absolute top-1/2 right-0 translate-x-1/2 -translate-y-16 pointer-events-none opacity-20">
                                    <ArrowRight className="w-8 h-8 text-[#14b8a6]" />
                                </div>
                            )}
                        </div>
                    );
                })}
            </div>
        </section>
    );
}
