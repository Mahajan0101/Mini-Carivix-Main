import { useRef, useState, useEffect } from 'react';
import { Upload, Mic, Sparkles, Download, CheckCircle2, Zap, BarChart3, ArrowRight } from 'lucide-react';
import AIAnalysisImg from '../assets/ai-analysis.png';

export default function LandingSections() {
    // We use a separate key for each section to trigger re-renders/animations
    const [revealKeys, setRevealKeys] = useState({
        howItWorks: 0,
        keyBenefits: 0,
        whyCarivix: 0,
        whoItsFor: 0
    });

    const sectionRefs = {
        howItWorks: useRef<HTMLElement>(null),
        keyBenefits: useRef<HTMLElement>(null),
        whyCarivix: useRef<HTMLElement>(null),
        whoItsFor: useRef<HTMLElement>(null)
    };

    useEffect(() => {
        const observerOptions = {
            threshold: 0.2, // Trigger when 20% of section is visible
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                const sectionId = entry.target.getAttribute('data-section') as keyof typeof revealKeys;
                if (entry.isIntersecting) {
                    // When entering viewport, increment key to re-trigger reveal
                    setRevealKeys(prev => ({ ...prev, [sectionId]: prev[sectionId] + 1 }));
                }
            });
        }, observerOptions);

        Object.values(sectionRefs).forEach(ref => {
            if (ref.current) observer.observe(ref.current);
        });

        return () => observer.disconnect();
    }, []);

    const renderAnimatedLetters = (text: string, startDelay: number, animKey: number, isGradient = false) => {
        return text.split('').map((char, i) => (
            <span
                key={`${animKey}-${i}`}
                className={`inline-block animate-reveal ${isGradient ? 'bg-gradient-to-r from-[#14b8a6] to-[#0ea5e9] bg-clip-text text-transparent' : ''}`}
                style={{ 
                    animationDelay: `${startDelay + (i * 0.03)}s`,
                    whiteSpace: char === ' ' ? 'pre' : 'normal'
                }}
            >
                {char}
            </span>
        ));
    };

    return (
        <div className="text-[var(--text-secondary)] pb-20 transition-colors duration-300 relative overflow-hidden bg-transparent">
            <div className="absolute inset-0 bg-grid-pattern opacity-[0.05] pointer-events-none"></div>
            
            {/* How It Works Section */}
            <section 
                ref={sectionRefs.howItWorks} 
                data-section="howItWorks"
                className="py-24 px-6 max-w-7xl mx-auto"
            >
                <h2 className="text-4xl md:text-5xl font-black text-center text-[var(--text-primary)] mb-20 tracking-tighter">
                    {renderAnimatedLetters("How It ", 0.1, revealKeys.howItWorks)}
                    <span className="text-[#14b8a6]">{renderAnimatedLetters("Works", 0.3, revealKeys.howItWorks)}</span>
                </h2>
                <div className="flex flex-col md:flex-row justify-between items-center md:items-start gap-8 relative">
                    {/* Step 1 */}
                    <div className="flex-1 flex flex-col items-center text-center group/item transition-all duration-300 hover:scale-[1.05] w-full">
                        <div className="mb-6 px-4 py-1.5 bg-[var(--bg-secondary)] border border-[var(--border-color)] rounded-full text-[10px] font-black uppercase tracking-widest text-[#14b8a6] shadow-sm">
                            Step 01
                        </div>
                        <div className="w-28 h-28 rounded-[2.5rem] bg-gradient-to-b from-teal-500/20 to-teal-500/0 border border-[var(--border-color)] flex flex-col items-center justify-center mb-8 shadow-xl shadow-black/5 relative">
                            <div className="absolute inset-0 bg-grid-pattern opacity-10 rounded-[2.5rem]"></div>
                            <Upload className="w-10 h-10 text-[#14b8a6] relative z-10" />
                        </div>
                        <h3 className="text-xl font-black text-[var(--text-primary)] mb-3 tracking-tight">Upload Data</h3>
                        <p className="text-sm text-[var(--text-secondary)] leading-relaxed font-light px-4">CSV / Excel / Google Sheets / API</p>
                    </div>

                    <div className="hidden md:flex mt-28 text-gray-700">
                        <ArrowRight className="w-6 h-6 opacity-20" />
                    </div>

                    {/* Step 2 */}
                    <div className="flex-1 flex flex-col items-center text-center group/item transition-all duration-300 hover:scale-[1.05] w-full">
                        <div className="mb-6 px-4 py-1.5 bg-[var(--bg-secondary)] border border-[var(--border-color)] rounded-full text-[10px] font-black uppercase tracking-widest text-[#0ea5e9] shadow-sm">
                            Step 02
                        </div>
                        <div className="w-28 h-28 rounded-[2.5rem] bg-gradient-to-b from-sky-500/20 to-sky-500/0 border border-[var(--border-color)] flex flex-col items-center justify-center mb-8 shadow-xl shadow-black/5 relative">
                            <div className="absolute inset-0 bg-grid-pattern opacity-10 rounded-[2.5rem]"></div>
                            <Mic className="w-10 h-10 text-[#0ea5e9] relative z-10" />
                        </div>
                        <h3 className="text-xl font-black text-[var(--text-primary)] mb-3 tracking-tight">Ask Questions</h3>
                        <p className="text-sm text-[var(--text-secondary)] leading-relaxed font-light px-4">Voice or Natural Language</p>
                    </div>

                    <div className="hidden md:flex mt-28 text-gray-700">
                        <ArrowRight className="w-6 h-6 opacity-20" />
                    </div>

                    {/* Step 3 */}
                    <div className="flex-1 flex flex-col items-center text-center group/item transition-all duration-300 hover:scale-[1.05] w-full">
                        <div className="mb-6 px-4 py-1.5 bg-[var(--bg-secondary)] border border-[var(--border-color)] rounded-full text-[10px] font-black uppercase tracking-widest text-[#14b8a6] shadow-sm">
                            Step 03
                        </div>
                        <div className="w-28 h-28 rounded-[2.5rem] bg-gradient-to-b from-teal-500/20 to-teal-500/0 border border-[var(--border-color)] flex flex-col items-center justify-center mb-8 shadow-xl shadow-black/5 relative">
                            <div className="absolute inset-0 bg-grid-pattern opacity-10 rounded-[2.5rem]"></div>
                            <Sparkles className="w-10 h-10 text-[#14b8a6] relative z-10" />
                        </div>
                        <h3 className="text-xl font-black text-[var(--text-primary)] mb-3 tracking-tight">Get Answers</h3>
                        <p className="text-sm text-[var(--text-secondary)] leading-relaxed font-light px-4">Auto-generated charts + GPT summary</p>
                    </div>

                    <div className="hidden md:flex mt-28 text-gray-700">
                        <ArrowRight className="w-6 h-6 opacity-20" />
                    </div>

                    {/* Step 4 */}
                    <div className="flex-1 flex flex-col items-center text-center group/item transition-all duration-300 hover:scale-[1.05] w-full">
                        <div className="mb-6 px-4 py-1.5 bg-[var(--bg-secondary)] border border-[var(--border-color)] rounded-full text-[10px] font-black uppercase tracking-widest text-[#0ea5e9] shadow-sm">
                            Step 04
                        </div>
                        <div className="w-28 h-28 rounded-[2.5rem] bg-gradient-to-b from-sky-500/20 to-sky-500/0 border border-[var(--border-color)] flex flex-col items-center justify-center mb-8 shadow-xl shadow-black/5 relative">
                            <div className="absolute inset-0 bg-grid-pattern opacity-10 rounded-[2.5rem]"></div>
                            <Download className="w-10 h-10 text-[#0ea5e9] relative z-10" />
                        </div>
                        <h3 className="text-xl font-black text-[var(--text-primary)] mb-3 tracking-tight">Act or Export</h3>
                        <p className="text-sm text-[var(--text-secondary)] leading-relaxed font-light px-4">PDF, PNG, or Live Sharing</p>
                    </div>
                </div>
            </section>

            {/* Key Benefits Section */}
            <section 
                ref={sectionRefs.keyBenefits} 
                data-section="keyBenefits"
                className="py-24 px-6 relative z-10"
            >
                <div className="max-w-7xl mx-auto">
                    <h2 className="text-4xl md:text-5xl font-black text-center text-[var(--text-primary)] mb-20 tracking-tighter">
                        {renderAnimatedLetters("Key ", 0.1, revealKeys.keyBenefits)}
                        <span className="text-[#0ea5e9]">{renderAnimatedLetters("Benefits", 0.3, revealKeys.keyBenefits)}</span>
                    </h2>
                    <div className="grid md:grid-cols-4 gap-8">
                        <BenefitCard
                            icon={Mic}
                            title="Voice Input"
                            description="Speak or type your question; CARIVIX listens and understands context."
                            color="text-[#14b8a6]"
                        />
                        <BenefitCard
                            icon={BarChart3}
                            title="Smart Visuals"
                            description="Beautiful charts generated automatically, tailored to your specific query."
                            color="text-[#0ea5e9]"
                        />
                        <BenefitCard
                            icon={Sparkles}
                            title="GPT-4 Insights"
                            description="A narrative analysis that a human expert might write, ready in seconds."
                            color="text-[#14b8a6]"
                        />
                        <BenefitCard
                            icon={Zap}
                            title="Zero Config"
                            description="No technical setup or coding required. Just plug in your data and ask."
                            color="text-[#0ea5e9]"
                        />
                    </div>
                </div>
            </section>

            {/* Why CARIVIX Section */}
            <section 
                ref={sectionRefs.whyCarivix} 
                data-section="whyCarivix"
                className="py-32 px-6 max-w-7xl mx-auto"
            >
                <div className="grid md:grid-cols-2 gap-20 items-center">
                    <div className="space-y-8">
                        <h2 className="text-5xl font-black text-[var(--text-primary)] tracking-tighter">
                            {renderAnimatedLetters("Why CARIVIX", 0.1, revealKeys.whyCarivix)}
                        </h2>
                        <p className="text-2xl font-light text-[#14b8a6] leading-relaxed">
                            We believe data should be <span className="font-bold text-[var(--text-primary)] italic">accessible to everyone.</span>
                        </p>
                        <div className="space-y-6 text-[var(--text-secondary)] leading-relaxed text-lg font-light">
                            <p>
                                We break down barriers to data access, turning complex columns into simple, visual stories. Traditional BI tools consume time and require technical expertise.
                            </p>
                            <p className="bg-[var(--bg-secondary)] p-6 rounded-2xl border-l-4 border-[#14b8a6]">
                                Built on <span className="text-[var(--text-primary)] font-bold">GPT-4</span> and intelligent visualization engines — CARIVIX empowers decision-making across industries and languages.
                            </p>
                        </div>
                    </div>
                    <div className="relative group">
                        <div className="rounded-[3rem] overflow-hidden border border-white/10 shadow-2xl transition-all group-hover:border-[#14b8a6]/40">
                            <img
                                src={AIAnalysisImg}
                                alt="AI Analysis"
                                className="w-full h-[450px] object-cover"
                            />
                        </div>
                        <div className="absolute -bottom-8 -right-8 bg-[var(--bg-secondary)] p-8 rounded-3xl shadow-2xl flex items-center space-x-4 border border-[var(--border-color)] group-hover:scale-105 transition-transform">
                            <div className="bg-gradient-to-br from-[#14b8a6] to-[#0ea5e9] p-3 rounded-xl">
                                <Sparkles className="w-6 h-6 text-white" />
                            </div>
                            <div>
                                <p className="text-[var(--text-primary)] font-black text-sm tracking-widest uppercase">GPT-4 Powered</p>
                                <p className="text-[#14b8a6]/80 text-xs font-bold">Advanced Intelligence</p>
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            {/* Who It's For Section */}
            <section 
                ref={sectionRefs.whoItsFor} 
                data-section="whoItsFor"
                className="py-24 px-6 relative z-10"
            >
                <div className="max-w-4xl mx-auto text-center">
                    <h2 className="text-4xl md:text-5xl font-black text-[var(--text-primary)] mb-20 tracking-tighter">
                        {renderAnimatedLetters("Who It's ", 0.1, revealKeys.whoItsFor)}
                        <span className="text-[#14b8a6]">{renderAnimatedLetters("For", 0.3, revealKeys.whoItsFor)}</span>
                    </h2>
                    <div className="grid gap-4">
                        <TargetItem text="Startup founders who want fast business insights" />
                        <TargetItem text="Analysts and researchers needing clarity without coding" />
                        <TargetItem text="Educators and students exploring data storytelling" />
                        <TargetItem text="Policy makers and government teams looking for clear summaries" />
                        <TargetItem text="SMEs and e-commerce teams who want decisions, not dashboards" />
                    </div>
                </div>
            </section>
        </div>
    );
}

function BenefitCard({ icon: Icon, title, description, color }: { icon: any, title: string, description: string, color: string }) {
    const bgGrad = color.includes('0ea5e9') || color.includes('sky') || color.includes('blue') ? 'from-sky-500/20 to-sky-500/0' : 'from-teal-500/20 to-teal-500/0';

    return (
        <div className={`flex flex-col items-center text-center group border border-[var(--border-color)] bg-[var(--bg-secondary)] rounded-[3rem] p-10 transition-all duration-300 hover:scale-[1.05] hover:shadow-[0_20px_50px_rgba(0,0,0,0.1)] hover:border-[#14b8a6]/30`}>
            <div className={`w-24 h-24 rounded-[2.5rem] bg-gradient-to-b ${bgGrad} border border-[var(--border-color)] flex flex-col items-center justify-center mb-8 shadow-lg shadow-black/5 relative transition-transform duration-300 group-hover:scale-110`}>
                <div className="absolute inset-0 bg-grid-pattern opacity-10 rounded-[2.5rem]"></div>
                <Icon className={`w-10 h-10 ${color} relative z-10`} />
            </div>
            <h3 className="text-xl font-black text-[var(--text-primary)] mb-3 tracking-tight">{title}</h3>
            <p className="text-sm text-[var(--text-secondary)] leading-relaxed font-light px-2">{description}</p>
        </div>
    );
}

function TargetItem({ text }: { text: string }) {
    return (
        <div className="flex items-center space-x-6 p-6 rounded-[2rem] bg-transparent border border-[var(--border-color)] hover:bg-[var(--bg-secondary)] hover:-translate-y-1 transition-all text-left group cursor-default shadow-sm relative overflow-hidden">
            <div className="absolute inset-0 bg-gradient-to-r from-teal-500/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity"></div>
            <div className="w-14 h-14 rounded-[1.5rem] bg-gradient-to-b from-teal-500/20 to-teal-500/0 border border-[var(--border-color)] flex items-center justify-center relative shrink-0">
                <div className="absolute inset-0 bg-grid-pattern opacity-10 rounded-[1.5rem]"></div>
                <CheckCircle2 className="w-6 h-6 text-[#14b8a6] relative z-10" />
            </div>
            <span className="text-lg font-medium text-[var(--text-secondary)] group-hover:text-[var(--text-primary)] transition-colors tracking-wide relative z-10">{text}</span>
        </div>
    );
}
