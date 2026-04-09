"use client";
import React, { useState, useCallback } from "react";
import axios from "axios";
import { UploadCloud, Search, CheckCircle2, ChevronRight, FileText, Loader2 } from "lucide-react";
import ReactMarkdown from "react-markdown";
import { useDropzone } from "react-dropzone";
import { motion, AnimatePresence } from "framer-motion";

export default function Home() {
  const [mode, setMode] = useState<"SEARCH" | "DOC">("SEARCH");
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [synthesis, setSynthesis] = useState<any>(null);
  
  // Doc mode state
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [docUploaded, setDocUploaded] = useState(false);
  const [chatAnswer, setChatAnswer] = useState("");

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      setUploadedFile(acceptedFiles[0]);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "application/pdf": [".pdf"] },
    maxFiles: 1,
  });

  const handleUpload = async () => {
    if (!uploadedFile) return;
    setLoading(true);
    const formData = new FormData();
    formData.append("file", uploadedFile);
    
    try {
      await axios.post("http://localhost:8000/upload", formData);
      setDocUploaded(true);
    } catch (err) {
      console.error(err);
      alert("Failed to upload document");
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async () => {
    if (!query) return;
    setLoading(true);
    setSynthesis(null);
    setChatAnswer("");
    
    try {
      if (mode === "SEARCH") {
        const res = await axios.post("http://localhost:8000/research", {
          query, min_year: 2020, max_results_per_source: 3, relevance_threshold: 10
        });
        setSynthesis(res.data.synthesis);
      } else {
        const res = await axios.post("http://localhost:8000/chat_doc", {
          question: query, filename: uploadedFile?.name
        });
        setChatAnswer(res.data.answer);
      }
    } catch (err) {
      console.error(err);
      alert("Failed to fetch response");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex text-white font-sans selection:bg-indigo-500/30">
      
      {/* SIDEBAR */}
      <div className="w-80 border-r border-white/10 bg-black p-6 flex flex-col gap-8 h-screen sticky top-0">
        <div>
          <h1 className="text-xl font-semibold tracking-tight mb-1 flex items-center gap-2">
            <div className="w-6 h-6 rounded-md bg-indigo-500 grid place-items-center">
              <Search size={14} />
            </div>
            Nexus AI
          </h1>
          <p className="text-xs text-white/40">Multi-Agent Research System</p>
        </div>

        <div className="flex bg-[#111] p-1 rounded-lg">
          <button 
            onClick={() => setMode("SEARCH")}
            className={`flex-1 py-1.5 text-xs font-semibold rounded-md transition-all ${mode === "SEARCH" ? "bg-white/10 text-white" : "text-white/40 hover:text-white"}`}>
            Global Web
          </button>
          <button 
            onClick={() => setMode("DOC")}
            className={`flex-1 py-1.5 text-xs font-semibold rounded-md transition-all ${mode === "DOC" ? "bg-white/10 text-white" : "text-white/40 hover:text-white"}`}>
            Stored PDF
          </button>
        </div>

        {mode === "DOC" && (
          <div className="flex flex-col gap-3">
            <div 
              {...getRootProps()} 
              className={`p-6 border border-dashed rounded-xl flex flex-col items-center justify-center gap-2 text-center transition-all cursor-pointer ${isDragActive ? 'border-indigo-500 bg-indigo-500/10' : 'border-white/10 hover:border-white/20 hover:bg-white/5'}`}
            >
              <input {...getInputProps()} />
              {uploadedFile ? (
                <CheckCircle2 className="text-green-400" size={24} />
              ) : (
                <UploadCloud className="text-white/40" size={24} />
              )}
              
              <p className="text-xs text-white/60">
                {uploadedFile ? uploadedFile.name : "Drag & drop PDF here"}
              </p>
            </div>
            
            {uploadedFile && !docUploaded && (
              <button onClick={handleUpload} disabled={loading} className="w-full py-2 bg-indigo-600 hover:bg-indigo-500 rounded-lg text-sm font-semibold transition-colors disabled:opacity-50 flex justify-center">
                {loading ? <Loader2 className="animate-spin" size={16} /> : "Upload to VectorDB"}
              </button>
            )}
            {docUploaded && (
              <div className="text-xs text-green-400 flex items-center justify-center gap-1 bg-green-400/10 py-2 rounded-lg">
                <CheckCircle2 size={14} /> Document Ingested
              </div>
            )}
          </div>
        )}
      </div>

      {/* MAIN CONTENT AREA */}
      <div className="flex-1 max-w-4xl mx-auto p-12 pt-24 min-h-screen flex flex-col">
        
        {/* INPUT AREA */}
        <div className="mb-12">
          <h2 className="text-4xl font-semibold tracking-tight mb-6">
            {mode === "SEARCH" ? "What are we researching today?" : "Ask a question about the document"}
          </h2>
          <div className="relative group">
            <div className="absolute -inset-0.5 bg-gradient-to-r from-indigo-500 to-purple-500 rounded-xl blur opacity-30 group-hover:opacity-50 transition duration-1000 group-hover:duration-200"></div>
            <div className="relative flex items-center bg-[#111] border border-white/10 rounded-xl overflow-hidden focus-within:border-white/30 transition-colors">
              <input 
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
                placeholder={mode === "SEARCH" ? "e.g., Latest advancements in multi-agent RL..." : "e.g., What is the main conclusion?"}
                className="w-full bg-transparent border-none outline-none text-white px-6 py-4 text-base placeholder:text-white/20"
              />
              <button 
                onClick={handleSearch}
                disabled={loading || (mode === "DOC" && !docUploaded)}
                className="mx-3 bg-white/10 hover:bg-white/20 p-2 rounded-lg text-white transition-colors disabled:opacity-30 flex items-center justify-center"
              >
                {loading ? <Loader2 size={18} className="animate-spin" /> : <ChevronRight size={18} />}
              </button>
            </div>
          </div>
        </div>

        {/* RESULTS AREA */}
        <AnimatePresence>
          {synthesis && mode === "SEARCH" && (
            <motion.div 
              initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} 
              className="glass p-8 rounded-2xl flex flex-col gap-8 flex-1"
            >
              <div>
                <h3 className="text-lg font-semibold border-b border-white/10 pb-2 mb-4">Executive Summary</h3>
                <div className="prose prose-invert max-w-none text-white/80 leading-relaxed marker:text-indigo-500 prose-a:text-indigo-400 prose-a:no-underline hover:prose-a:underline">
                  <ReactMarkdown>{synthesis.executive_summary}</ReactMarkdown>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-8">
                <div>
                  <h3 className="text-sm font-semibold text-white/50 uppercase tracking-wider mb-4">Consensus Findings</h3>
                  <ul className="space-y-3">
                    {synthesis.consensus_findings?.map((f: string, i: number) => (
                      <li key={i} className="flex gap-3 text-sm text-white/80"><ChevronRight size={16} className="text-green-500 shrink-0 mt-0.5" /> <ReactMarkdown>{f}</ReactMarkdown></li>
                    ))}
                  </ul>
                </div>
                <div>
                  <h3 className="text-sm font-semibold text-white/50 uppercase tracking-wider mb-4">Research Gaps</h3>
                  <ul className="space-y-3">
                    {synthesis.research_gaps?.map((f: string, i: number) => (
                      <li key={i} className="flex gap-3 text-sm text-white/80"><ChevronRight size={16} className="text-orange-500 shrink-0 mt-0.5" /> <ReactMarkdown>{f}</ReactMarkdown></li>
                    ))}
                  </ul>
                </div>
              </div>

              <div>
                <h3 className="text-sm font-semibold text-white/50 uppercase tracking-wider mb-4">Top Sources</h3>
                <div className="grid gap-3">
                  {synthesis.top_papers?.map((p: any, i: number) => (
                    <div key={i} className="bg-black/50 p-4 rounded-lg flex gap-4 items-start border border-white/5">
                      <FileText className="text-indigo-500 shrink-0 mt-1" size={18} />
                      <div>
                        <h4 className="font-medium text-white/90 text-sm"><ReactMarkdown>{p.title}</ReactMarkdown></h4>
                        <p className="text-xs text-white/50 mt-1"><ReactMarkdown>{p.rationale}</ReactMarkdown></p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </motion.div>
          )}

          {chatAnswer && mode === "DOC" && (
            <motion.div 
              initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} 
              className="glass p-8 rounded-2xl flex-1"
            >
              <h3 className="text-sm font-semibold text-white/50 uppercase tracking-wider mb-4 flex items-center gap-2">
                <FileText size={16}/> Document Insights
              </h3>
              <div className="prose prose-invert max-w-none text-white/80 leading-relaxed text-lg prose-a:text-indigo-400 prose-a:no-underline hover:prose-a:underline">
                <ReactMarkdown>{chatAnswer}</ReactMarkdown>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
        
      </div>
    </div>
  );
}
