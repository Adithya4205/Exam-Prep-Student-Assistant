import {useState} from "react";
import api from "@/services/api";
import type {Slide} from "@/services/slidesService";

export default function StudyQuestion({slides}:{slides:Slide[]}) {
  const [id, pick] = useState("");
  const [question, setQuestion] = useState("");
  const [result, show] = useState("");
  const [busy, setBusy] = useState(false);
  return <form className="card lg:col-span-2 space-y-4" onSubmit={async e=>{
    e.preventDefault();
    setBusy(true);show("");
    try {
      const {data}=await api.post("/ask",{slide_id:Number(id),question});
      show(data.answer + (data.page ? " · Page "+data.page : "") + (data.mode==="local" ? " · From your notes" : " · Groq"));
    }catch{show("Unable to answer. Check your document or try again.")}
    finally{setBusy(false)}
  }}>
    <h2 className="text-xl font-bold">Ask your notes</h2>
    <select className="w-full border rounded-lg p-3" aria-label="Document" required value={id} onChange={e=>{pick(e.target.value);show("")}}>
      <option value="">Choose an uploaded document</option>
      {slides.map(f=><option key={f.id} value={f.id}>{f.title||f.file_name}</option>)}
    </select>
    <input className="w-full border rounded-lg p-3" aria-label="Question" placeholder="What would you like to know?" value={question} onChange={e=>setQuestion(e.target.value)} minLength={2} maxLength={800} required/>
    <button disabled={busy||!slides.length} className="btn btn-primary">{busy?"Searching…":"Ask question"}</button>
    <p role="status">{result}</p>
  </form>
}
