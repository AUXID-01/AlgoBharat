"use client";

import { useState } from "react";

type LogSource = "UI" | "AGENT" | "CONSENT" | "ROUTER" | "ALGorand";

interface LogEntry {
  source: LogSource;
  msg: string;
}

export default function Home() {
  const [query, setQuery] = useState("");
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);

  const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

  const handleAnalyze = async () => {
    if (!query.trim()) return;
    
    setLoading(true);
    setResult(null);
    setLogs([]);

    // Step 1: Add log
    setLogs((prev) => [...prev, { source: "UI", msg: "[UI] Sending request to AgentGuard..." }]);
    
    // Step 2: Wait 500ms -> [AGENT] Evaluating query...
    await sleep(500);
    setLogs((prev) => [...prev, { source: "AGENT", msg: "[AGENT] Evaluating query..." }]);
    
    // Step 3: Wait 500ms
    await sleep(500);
    const isPremium = query.toLowerCase().includes("analyze") || query.toLowerCase().includes("prediction") || query.toLowerCase().includes("insights");
    if (isPremium) {
      setLogs((prev) => [...prev, { source: "AGENT", msg: "[AGENT] Decision: premium" }]);
    } else {
      setLogs((prev) => [...prev, { source: "AGENT", msg: "[AGENT] Decision: free" }]);
    }
    
    // Step 4: If premium
    if (isPremium) {
      await sleep(500); // 500ms wait
      setLogs((prev) => [...prev, { source: "CONSENT", msg: "[CONSENT] Generating consent proof..." }]);
      await sleep(200);
      setLogs((prev) => [...prev, { source: "CONSENT", msg: "[CONSENT] Hashing..." }]);
      await sleep(200);
      setLogs((prev) => [...prev, { source: "ROUTER", msg: "[ROUTER] Payment required detected" }]);
      await sleep(200);
      setLogs((prev) => [...prev, { source: "ALGorand", msg: "[ALGorand] Sending transaction..." }]);
      await sleep(2000); // give the backend a chance to process the tx block
      setLogs((prev) => [...prev, { source: "ALGorand", msg: "[ALGorand] Transaction confirmed" }]);
    } else {
       await sleep(500); // if free, just small wait
    }

    // Step 5: Finally
    setLogs((prev) => [...prev, { source: "ROUTER", msg: "[ROUTER] Fetching result..." }]);

    // Fetch call
    try {
      const response = await fetch("http://localhost:8000/analyze", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          user_id: "user_1",
          query: query
        })
      });
      
      const data = await response.json();
      setResult(data);
    } catch (err: any) {
      setLogs((prev) => [...prev, { source: "ROUTER", msg: `[ROUTER] Error fetching result: ${err.message}` }]);
    } finally {
      setLoading(false);
    }
  };

  const getLogColor = (source: LogSource) => {
    switch (source) {
      case "AGENT": return "text-blue-400";
      case "ROUTER": return "text-yellow-400";
      case "CONSENT": return "text-purple-400";
      case "ALGorand": return "text-green-400";
      default: return "text-neutral-300";
    }
  };

  return (
    <div className="min-h-screen bg-black text-white p-8 font-sans selection:bg-purple-900 overflow-x-hidden">
      <div className="max-w-6xl mx-auto space-y-12">
        
        {/* Header */}
        <header className="border-b border-neutral-800 pb-8 pt-4">
          <div className="flex items-center space-x-3">
             <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-purple-600 shadow-[0_0_15px_rgba(147,51,234,0.5)]"></div>
             <h1 className="text-4xl font-extrabold tracking-tight bg-gradient-to-r from-blue-400 via-purple-500 to-green-400 bg-clip-text text-transparent">
               AgentGuard
             </h1>
          </div>
          <p className="text-neutral-500 mt-3 font-medium">AI-powered deterministic payment router.</p>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          
          {/* Section A: Input Section */}
          <section className="bg-neutral-900/50 backdrop-blur-md border border-neutral-800 rounded-2xl p-6 shadow-2xl flex flex-col space-y-6 relative overflow-hidden group">
            <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-blue-500 to-purple-600 opacity-50 group-hover:opacity-100 transition-opacity"></div>
            <h2 className="text-lg font-bold text-neutral-200 flex items-center gap-2">
               <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 text-purple-400" viewBox="0 0 20 20" fill="currentColor"><path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" clipRule="evenodd" /></svg>
               Command Input
            </h2>
            <div className="flex-1">
              <label className="text-xs text-neutral-500 uppercase tracking-widest mb-3 block">Query Target</label>
              <textarea 
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Ex: analyze reliance stock trends and return prediction..."
                className="w-full h-36 bg-black/60 border border-neutral-800 rounded-xl p-4 text-sm focus:outline-none focus:border-purple-500/50 focus:ring-1 focus:ring-purple-500/50 transition-all resize-none shadow-inner text-neutral-200 placeholder-neutral-700"
              />
            </div>
            <button 
              onClick={handleAnalyze}
              disabled={loading || !query.trim()}
              className="w-full bg-neutral-100 text-black hover:bg-white font-bold py-4 rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-[0_0_20px_rgba(255,255,255,0.1)] hover:shadow-[0_0_25px_rgba(255,255,255,0.3)] hover:scale-[1.02] active:scale-[0.98]"
            >
              {loading ? "Processing Pipeline..." : "Analyze"}
            </button>
          </section>

          {/* Section B: Live Logs Panel */}
          <section className="bg-[#0a0a0a] border border-neutral-800 rounded-2xl p-0 shadow-2xl flex flex-col overflow-hidden relative">
            <div className="bg-neutral-900 border-b border-neutral-800 px-6 py-4 flex items-center justify-between">
               <h2 className="text-sm font-bold text-neutral-300 uppercase tracking-widest flex items-center gap-2">
                 <span className="w-2 h-2 rounded-full bg-green-500 shadow-[0_0_8px_rgba(34,197,94,0.8)] animate-pulse"></span>
                 Live Pipeline Logs
               </h2>
               <div className="flex gap-1.5">
                  <div className="w-3 h-3 rounded-full bg-neutral-700"></div>
                  <div className="w-3 h-3 rounded-full bg-neutral-700"></div>
                  <div className="w-3 h-3 rounded-full bg-neutral-700"></div>
               </div>
            </div>
            <div className="h-[360px] overflow-y-auto font-mono text-[13px] bg-black p-6 space-y-3 leading-relaxed custom-scrollbar">
              {logs.length === 0 ? (
                <div className="h-full flex items-center justify-center text-neutral-700 italic">
                  Awaiting instructions...
                </div>
              ) : (
                logs.map((log, idx) => (
                  <div key={idx} className={`${getLogColor(log.source)} opacity-0 animate-[fadeIn_0.3s_ease-out_forwards] flex gap-3`}>
                    <span className="opacity-40 select-none">❯</span>
                    <span>{log.msg}</span>
                  </div>
                ))
              )}
            </div>
          </section>

          {/* Section C: Result Panel */}
          <section className="bg-neutral-900/50 backdrop-blur-md border border-neutral-800 rounded-2xl p-6 shadow-2xl flex flex-col relative overflow-hidden">
            <h2 className="text-lg font-bold text-neutral-200 mb-6 flex items-center gap-2">
               <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 text-green-400" viewBox="0 0 20 20" fill="currentColor"><path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" /></svg>
               Result Synthesis
            </h2>
            
            {!result && !loading && (
              <div className="flex-1 flex items-center justify-center border-2 border-dashed border-neutral-800/80 rounded-xl relative overflow-hidden group">
                <div className="absolute inset-0 bg-neutral-800/20 group-hover:bg-neutral-800/30 transition-colors"></div>
                <p className="text-neutral-500 font-medium z-10">System idle.</p>
              </div>
            )}
            
            {loading && !result && (
              <div className="flex-1 flex flex-col items-center justify-center space-y-4">
                <div className="w-10 h-10 border-4 border-neutral-800 border-t-purple-500 rounded-full animate-spin shadow-[0_0_15px_rgba(147,51,234,0.3)]"></div>
                <p className="text-sm font-medium text-neutral-400 animate-pulse">Awaiting network callback...</p>
              </div>
            )}

            {result && (
              <div className="space-y-5 flex-1 overflow-y-auto pr-2 opacity-0 animate-[fadeIn_0.5s_ease-out_forwards]">
                <div className="flex items-center justify-between bg-black/60 p-4 rounded-xl border border-neutral-800/80 shadow-inner">
                  <span className="text-xs text-neutral-500 uppercase tracking-widest font-bold">API Route Status</span>
                  <span className={`px-3 py-1.5 rounded text-xs font-black tracking-widest uppercase ${result.type === 'premium' || result.tx_id ? 'bg-purple-900/30 text-purple-400 border border-purple-500/30' : 'bg-emerald-900/30 text-emerald-400 border border-emerald-500/30'}`}>
                    {result.type || (result.tx_id ? "Premium" : "Free")}
                  </span>
                </div>

                <div className="bg-black/40 p-5 rounded-xl border border-neutral-800/50 shadow-inner">
                  <h3 className="text-xs font-bold text-neutral-500 uppercase tracking-widest mb-4">Payload Values</h3>
                  <div className="grid grid-cols-2 gap-4">
                     <div>
                        <p className="text-xs text-neutral-600 uppercase tracking-wider mb-1">Asset Model</p>
                        <p className="font-bold text-blue-300 text-lg">{result.data?.stock || "Unknown"}</p>
                     </div>
                     <div>
                        <p className="text-xs text-neutral-600 uppercase tracking-wider mb-1">Spot Price</p>
                        <p className="font-mono font-bold text-emerald-400 text-lg">₹{result.data?.price || "---"}</p>
                     </div>
                  </div>
                  {result.data?.analysis && (
                    <div className="pt-4 border-t border-neutral-800/50 mt-4">
                      <p className="text-xs text-neutral-600 uppercase tracking-wider mb-2">Predictive Analysis</p>
                      <p className="text-sm text-neutral-300 leading-relaxed font-medium">{result.data.analysis}</p>
                    </div>
                  )}
                </div>

                {(result.type === "premium" || result.tx_id) && (
                  <div className="bg-black/60 p-5 rounded-xl border border-neutral-800/80 shadow-[0_0_20px_rgba(0,0,0,0.5)]">
                     <h3 className="text-xs font-bold text-neutral-500 uppercase tracking-widest mb-4">Blockchain Proof</h3>
                     <div className="space-y-4">
                        <div className="group">
                           <p className="text-[10px] text-neutral-600 uppercase tracking-widest mb-1.5">Consent Hash (Local Node)</p>
                           <p className="font-mono text-xs text-neutral-400 truncate bg-neutral-900 p-2 rounded border border-neutral-800 group-hover:border-purple-500/50 transition-colors" title={result.consent_hash}>{result.consent_hash}</p>
                        </div>
                        <div className="group">
                           <p className="text-[10px] text-neutral-600 uppercase tracking-widest mb-1.5">Transaction ID (TestNet)</p>
                           <p className="font-mono text-xs text-green-400 truncate bg-neutral-900 p-2 rounded border border-neutral-800 group-hover:border-green-500/50 transition-colors" title={result.tx_id}>{result.tx_id}</p>
                        </div>
                     </div>
                     
                     <a 
                       href={`https://testnet.algoexplorer.io/tx/${result.tx_id}`} 
                       target="_blank" 
                       rel="noopener noreferrer"
                       className="mt-6 flex items-center justify-center gap-2 w-full py-3 bg-neutral-800 hover:bg-neutral-700 hover:shadow-[0_0_15px_rgba(255,255,255,0.1)] text-center text-sm rounded-lg transition-all text-neutral-300 font-bold tracking-wide"
                     >
                       Explore Ledger Protocol ↗
                     </a>
                  </div>
                )}
              </div>
            )}
          </section>
        </div>
      </div>
      
      <style dangerouslySetInnerHTML={{__html: `
        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(5px); }
          to { opacity: 1; transform: translateY(0); }
        }
        .custom-scrollbar::-webkit-scrollbar {
          width: 8px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: #000;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: #333;
          border-radius: 10px;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb:hover {
          background: #555;
        }
      `}} />
    </div>
  );
}
