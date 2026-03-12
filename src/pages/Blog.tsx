import { useState, useMemo } from 'react';
import { ArrowRight, Search, X, ChevronLeft, Share2, Bookmark } from 'lucide-react';

const blogPosts = [
  {
    id: 1,
    title: "AI Strategy for 2026: Navigating the Next Frontier",
    excerpt: "Discover the key trends and strategies that will define the artificial intelligence landscape in the coming years. From agentic workflows to specialized models.",
    content: `
      <p>As we approach 2026, the landscape of Artificial Intelligence is shifting from simple chat interfaces to sophisticated <strong>Agentic Workflows</strong>. No longer is AI just providing answers; it's executing multi-step tasks across diverse software ecosystems.</p>
      <br/>
      <h4>1. The Rise of Domain-Specific Models</h4>
      <p>While general LLMs continue to impress, we are seeing a massive surge in specialized models trained on industry-specific data. Legal, medical, and engineering firms are deploying proprietary models that outperform general-purpose AI in accuracy and privacy compliance.</p>
      <br/>
      <h4>2. Edge AI and Real-time Processing</h4>
      <p>Privacy and latency concerns are driving data processing back to the edge. Local execution of AI models on devices—without cloud reliance—is becoming the standard for healthcare and personal productivity tools.</p>
      <br/>
      <h4>3. Ethical AI and Governance</h4>
      <p>Transparency is the new currency. Organizations are implementing strict AI governance frameworks to ensure traceability and eliminate bias in automated decision-making processes.</p>
    `,
    category: "AI Strategy",
    image: "/blog-1.png",
  },
  {
    id: 2,
    title: "The Future of Data Visualization in an AI-Driven World",
    excerpt: "How generative AI is transforming the way we interpret and interact with complex datasets. Learn about the new paradigms in visual storytelling.",
    content: `
      <p>Data visualization is no longer just about static bars and lines. In 2026, AI is transforming how we consume information through <strong>Generative Visual Analytics</strong>.</p>
      <br/>
      <h4>Interactive Narrative Flow</h4>
      <p>Imagine a dashboard that changes its visual structure based on the specific question you ask. AI now automatically selects the most effective chart type—Sankey loops for flow, Treemaps for hierarchy—in real-time as you explore data.</p>
      <br/>
      <h4>Predictive Visuals</h4>
      <p>We are moving beyond historical data. AI-driven visualizations now show "Ghost Trends"—shadow projections of multiple future scenarios based on current variables, allowing businesses to stress-test decisions visually before committing resources.</p>
      <br/>
      <h4>Human-Centric Design</h4>
      <p>AI is now optimizing color palettes, font weights, and layout density based on individual user cognitive loads, ensuring that critical insights never get lost in the noise.</p>
    `,
    category: "Data Science",
    image: "/blog-2.png",
  },
  {
    id: 3,
    title: "Building Scalable AI Platforms: A Practical Guide",
    excerpt: "Deep dive into the architecture requirements for modern AI applications. Scalability, security, and performance at the core of your infrastructure.",
    content: `
      <p>Scaling AI applications from a prototype to a global production environment requires a fundamental rethink of infrastructure. Here is the blueprint for 2026.</p>
      <br/>
      <h4>Vector Databases at Scale</h4>
      <p>Efficient retrieval-augmented generation (RAG) depends on optimized vector indexing. We explore how to manage billion-scale embeddings across distributed clusters while maintaining sub-100ms latency.</p>
      <br/>
      <h4>GPU Orchestration</h4>
      <p>Compute cost remains the biggest hurdle. Effective platforms now use dynamic GPU slicing and multi-tenant scheduling to maximize hardware utilization, reducing inference costs by up to 60%.</p>
      <br/>
      <h4>Security & Data Lineage</h4>
      <p>In a world of synthetic data, knowing the provenance of your training set is vital. We examine the implementation of cryptographic data lineage to ensure model integrity throughout the lifecycle.</p>
    `,
    category: "Engineering",
    image: "/blog-3.png",
  }
];

const categories = ['All', 'AI Strategy', 'Engineering', 'Data Science', 'Product'];

export default function Blog() {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [selectedPost, setSelectedPost] = useState<typeof blogPosts[0] | null>(null);

  // Search and Filter Logic
  const filteredPosts = useMemo(() => {
    return blogPosts.filter(post => {
      const matchesSearch = post.title.toLowerCase().includes(searchQuery.toLowerCase()) || 
                            post.excerpt.toLowerCase().includes(searchQuery.toLowerCase());
      const matchesCategory = selectedCategory === 'All' || post.category === selectedCategory;
      return matchesSearch && matchesCategory;
    });
  }, [searchQuery, selectedCategory]);

  return (
    <div className="min-h-[calc(100vh-4rem)] bg-gradient-mesh transition-colors duration-300 relative overflow-hidden">
      <div className="absolute inset-0 bg-circuit-pattern opacity-[0.03] pointer-events-none"></div>
      <div className="absolute inset-0 bg-dot-pattern opacity-[0.1] pointer-events-none"></div>
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 relative z-10">
        {/* Header Section */}
        <div className="text-center mb-16">
          <h1 className="text-5xl md:text-6xl font-black text-[var(--text-primary)] mb-6 tracking-tighter">
            <span className="inline-block animate-reveal" style={{ animationDelay: '0.1s' }}>Insights&nbsp;</span>
            <span className="inline-block animate-reveal" style={{ animationDelay: '0.2s' }}>&&nbsp;</span>
            <span className="inline-block bg-gradient-to-r from-[#14b8a6] to-[#0ea5e9] bg-clip-text text-transparent animate-reveal" style={{ animationDelay: '0.4s' }}>Innovation</span>
          </h1>
          <p className="text-xl text-[var(--text-secondary)] max-w-2xl mx-auto font-light leading-relaxed">
            Stay ahead of the curve with our latest thoughts on AI, data architecture, and the future of technology.
          </p>
        </div>

        {/* Search and Filters */}
        <div className="flex flex-col md:flex-row gap-4 mb-12 items-center justify-between">
          <div className="relative w-full md:w-96">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input 
              type="text" 
              placeholder="Search articles..." 
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-12 pr-4 py-3 bg-[var(--bg-secondary)] border border-[var(--border-color)] rounded-2xl focus:outline-none focus:ring-2 focus:ring-[#14b8a6]/50 text-[var(--text-primary)] transition-all font-medium"
            />
          </div>
          <div className="flex gap-2 overflow-x-auto pb-2 w-full md:w-auto">
            {categories.map((cat) => (
              <button 
                key={cat}
                onClick={() => setSelectedCategory(cat)}
                className={`px-6 py-2 rounded-xl text-xs font-black uppercase tracking-widest whitespace-nowrap transition-all ${
                  selectedCategory === cat 
                  ? 'bg-[#14b8a6] text-white shadow-lg shadow-[#14b8a6]/20' 
                  : 'bg-[var(--bg-secondary)] text-[var(--text-secondary)] border border-[var(--border-color)] hover:border-[#14b8a6]/50'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        {/* Blog Grid */}
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
          {filteredPosts.length > 0 ? (
            filteredPosts.map((post) => (
              <article 
                key={post.id}
                className="group bg-[var(--bg-secondary)] rounded-[2.5rem] border border-[var(--border-color)] overflow-hidden hover:shadow-2xl hover:-translate-y-2 transition-all duration-500 flex flex-col"
              >
                <div className="aspect-video overflow-hidden relative">
                  <img 
                    src={post.image} 
                    alt={post.title}
                    className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-700"
                  />
                  <div className="absolute top-4 left-4">
                    <span className="px-4 py-1.5 bg-black/40 backdrop-blur-md rounded-full text-[10px] font-black text-white uppercase tracking-widest border border-white/10">
                      {post.category}
                    </span>
                  </div>
                </div>
                
                <div className="p-8 flex-1 flex flex-col">
                  <h2 className="text-xl font-black text-[var(--text-primary)] mb-4 leading-tight group-hover:text-[#14b8a6] transition-colors">
                    {post.title}
                  </h2>
                  
                  <p className="text-sm text-[var(--text-secondary)] mb-6 line-clamp-3 font-medium leading-relaxed">
                    {post.excerpt}
                  </p>

                  <div className="mt-auto pt-6 border-t border-[var(--border-color)] flex items-center justify-end">
                    <button 
                      onClick={() => setSelectedPost(post)}
                      className="text-[#14b8a6] hover:text-[#0ea5e9] transition-colors flex items-center gap-2 group/btn"
                    >
                      <span className="text-xs font-black uppercase tracking-widest">Read More</span>
                      <ArrowRight className="w-4 h-4 group-hover/btn:translate-x-1 transition-transform" />
                    </button>
                  </div>
                </div>
              </article>
            ))
          ) : (
            <div className="col-span-full py-20 text-center">
              <p className="text-[var(--text-secondary)] text-lg">No articles found matching your criteria.</p>
              <button 
                onClick={() => { setSearchQuery(''); setSelectedCategory('All'); }}
                className="mt-4 text-[#14b8a6] hover:underline font-black uppercase tracking-widest text-xs"
              >
                Clear all filters
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Article Detail Modal */}
      {selectedPost && (
        <div className="fixed inset-0 z-[100] overflow-y-auto" aria-labelledby="modal-title" role="dialog" aria-modal="true">
          <div className="flex items-end justify-center min-h-screen pt-4 px-4 pb-20 text-center sm:block sm:p-0">
            {/* Background overlay */}
            <div 
              className="fixed inset-0 bg-black/80 backdrop-blur-xl transition-opacity" 
              aria-hidden="true"
              onClick={() => setSelectedPost(null)}
            ></div>

            <span className="hidden sm:inline-block sm:align-middle sm:h-screen" aria-hidden="true">&#8203;</span>

            <div className="inline-block align-bottom bg-[var(--bg-secondary)] rounded-[3rem] text-left overflow-hidden shadow-2xl transform transition-all sm:my-8 sm:align-middle sm:max-w-4xl sm:w-full border border-[var(--border-color)] animate-in fade-in zoom-in duration-300">
              <div className="relative">
                <div className="h-64 md:h-96 relative">
                  <img src={selectedPost.image} alt={selectedPost.title} className="w-full h-full object-cover" />
                  <div className="absolute inset-0 bg-gradient-to-t from-[var(--bg-secondary)] via-transparent to-transparent"></div>
                  <button 
                    onClick={() => setSelectedPost(null)}
                    className="absolute top-6 right-6 p-3 bg-black/20 backdrop-blur-md rounded-2xl text-white hover:bg-black/40 transition-all border border-white/10"
                  >
                    <X className="w-6 h-6" />
                  </button>
                </div>

                <div className="px-8 md:px-16 py-12 relative -mt-12">
                  <div className="flex items-center gap-4 mb-6">
                    <span className="px-6 py-2 bg-[#14b8a6] text-white rounded-full text-[10px] font-black uppercase tracking-[0.2em]">
                      {selectedPost.category}
                    </span>
                  </div>

                  <h1 className="text-4xl md:text-5xl font-black text-[var(--text-primary)] mb-8 tracking-tighter leading-tight">
                    {selectedPost.title}
                  </h1>

                  <div 
                    className="prose prose-invert max-w-none text-[var(--text-secondary)] font-medium leading-relaxed text-lg"
                    dangerouslySetInnerHTML={{ __html: selectedPost.content }}
                  ></div>

                  <div className="mt-16 pt-8 border-t border-[var(--border-color)] flex items-center justify-between">
                    <button 
                      onClick={() => setSelectedPost(null)}
                      className="flex items-center gap-2 text-[var(--text-secondary)] hover:text-[var(--text-primary)] font-black uppercase tracking-widest text-xs transition-colors"
                    >
                      <ChevronLeft className="w-4 h-4" />
                      Back to Blog
                    </button>
                    <div className="flex items-center gap-6">
                      <button className="flex items-center gap-2 text-gray-500 hover:text-[#14b8a6] transition-colors">
                        <Bookmark className="w-5 h-5" />
                      </button>
                      <button className="flex items-center gap-2 text-gray-500 hover:text-[#0ea5e9] transition-colors">
                        <Share2 className="w-5 h-5" />
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
