import { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import { Link } from "react-router-dom";
import { api, clearSession, currentUser, errorMessage } from "../api";
import Navbar from "../components/Navbar";
import PageWrapper from "../components/PageWrapper";

const button = "rounded-lg bg-white/10 px-4 py-2 font-medium hover:bg-white/20 disabled:opacity-50";
const field = "w-full rounded-lg border border-white/20 bg-neutral-900 p-3 text-white";

export default function DocumentQuery() {
  const [user, setUser] = useState(currentUser);
  const [documents, setDocuments] = useState([]);
  const [selected, setSelected] = useState("");
  const [file, setFile] = useState(null);
  const [inputVersion, setInputVersion] = useState(0);
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);
  const [pdfUrl, setPdfUrl] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [loadingDocuments, setLoadingDocuments] = useState(Boolean(user));

  useEffect(() => {
    if (!user) return;
    const controller = new AbortController();
    api.get("/documents", { signal: controller.signal }).then(({ data }) => {
      setDocuments(data);
      setSelected((previous) => previous || data[0]?.id || "");
    }).catch((failure) => {
      if (controller.signal.aborted) return;
      if (failure.response?.status === 401) {
        clearSession();
        setUser(null);
      } else {
        setError(errorMessage(failure, "Could not load your documents."));
      }
    }).finally(() => {
      if (!controller.signal.aborted) setLoadingDocuments(false);
    });
    return () => controller.abort();
  }, [user]);

  useEffect(() => {
    if (!pdfUrl) return;
    return () => URL.revokeObjectURL(pdfUrl);
  }, [pdfUrl]);

  function selectDocument(id) {
    setSelected(id);
    setQuestion("");
    setResult(null);
    setPdfUrl("");
  }

  async function run(action, fallback) {
    setBusy(true);
    setError("");
    try {
      await action();
    } catch (failure) {
      if (failure.response?.status === 401) {
        clearSession();
        setUser(null);
        selectDocument("");
      }
      setError(errorMessage(failure, fallback));
    } finally {
      setBusy(false);
    }
  }

  function upload(event) {
    event.preventDefault();
    if (!file) return;
    if (file.size > 10 * 1024 * 1024) {
      setError("PDFs can be up to 10 MB.");
      return;
    }
    run(async () => {
      const form = new FormData();
      form.append("file", file);
      const { data } = await api.post("/upload", form);
      setDocuments((previous) => [data, ...previous]);
      selectDocument(data.id);
      setFile(null);
      setInputVersion((version) => version + 1);
    }, "Could not upload this PDF.");
  }

  function ask(event) {
    event.preventDefault();
    if (!selected || !question.trim()) return;
    run(async () => {
      setResult(null);
      setPdfUrl("");
      const { data } = await api.post(`/documents/${selected}/query`, { query: question.trim() });
      setResult(data);
      const pdf = await api.get(`/documents/${selected}/pdf`, { responseType: "blob" });
      setPdfUrl(URL.createObjectURL(pdf.data));
    }, "Could not complete the document request.");
  }

  function remove() {
    if (!selected || !window.confirm("Delete the selected PDF?")) return;
    run(async () => {
      await api.delete(`/documents/${selected}`);
      const remaining = documents.filter((document) => document.id !== selected);
      setDocuments(remaining);
      selectDocument(remaining[0]?.id || "");
    }, "Could not delete this PDF.");
  }

  function renderCitationLinks(text) {
    const validIds = new Set(result.sources.map((source) => source.id));
    return text.replace(/\[(S\d+)\](?!\()/g, (match, id) =>
      validIds.has(id) ? `[${id}](#source-${id})` : match
    );
  }

  return (
    <PageWrapper>
      <div className="min-h-screen bg-black text-white">
        <Navbar />
        <main className="mx-auto max-w-3xl space-y-6 px-6 pb-12 pt-28">
          <h1 className="font-serif text-4xl font-bold">Ask a legal PDF</h1>
          {!user ? (
            <p><Link className="underline" to="/signin">Sign in</Link> to upload and query your PDFs.</p>
          ) : (
            <>
              <form onSubmit={upload} className="space-y-3 rounded-xl border border-white/15 p-5">
                <label htmlFor="pdf" className="block text-lg font-semibold">Upload a PDF</label>
                <p className="text-sm text-gray-300">Use a text-based PDF up to 10 MB. Relevant excerpts are sent to Gemini when you ask a question.</p>
                <input key={inputVersion} id="pdf" type="file" accept=".pdf,application/pdf" className={field}
                  disabled={busy} onChange={(event) => setFile(event.target.files[0] || null)} />
                <button className={button} disabled={busy || loadingDocuments || !file}>Upload PDF</button>
              </form>

              <form onSubmit={ask} className="space-y-3 rounded-xl border border-white/15 p-5">
                <label htmlFor="document" className="block font-semibold">Your documents</label>
                <select id="document" className={field} value={selected} disabled={busy || !documents.length}
                  onChange={(event) => selectDocument(event.target.value)}>
                  {!documents.length && <option value="">Upload a PDF to begin</option>}
                  {documents.map(({ id, filename }) => <option key={id} value={id}>{filename}</option>)}
                </select>
                <label htmlFor="question" className="block font-semibold">Question</label>
                <textarea id="question" className={field} value={question} maxLength={2000}
                  disabled={busy || !selected} onChange={(event) => setQuestion(event.target.value)} />
                <div className="flex flex-wrap gap-3">
                  <button className={button} disabled={busy || !selected || !question.trim()}>Ask about PDF</button>
                  <button type="button" className={button} disabled={busy || !selected} onClick={remove}>Delete PDF</button>
                </div>
              </form>
              {(busy || loadingDocuments) && <p role="status">Processing your request…</p>}
              {error && <p role="alert" className="text-red-300">{error}</p>}
              {result && (
                <section className="space-y-4 rounded-xl border border-white/15 p-5">
                  <h2 className="text-lg font-semibold">Answer</h2>
                  <div className="space-y-2 [&_a]:underline [&_ol]:list-decimal [&_ul]:list-disc [&_li]:ml-6">
                    <ReactMarkdown allowedElements={["a", "p", "em", "strong", "ul", "ol", "li", "blockquote", "code", "pre", "h2", "h3", "h4"]}
                      components={{ a: ({ href, children }) => /^#source-S\d+$/.test(href || "") ? <a href={href}>{children}</a> : <span>{children}</span> }}>
                      {renderCitationLinks(result.answer)}
                    </ReactMarkdown>
                  </div>
                  <h3 className="font-semibold">Retrieved PDF excerpts</h3>
                  {result.sources.map((source) => (
                    <details key={source.id} id={`source-${source.id}`} open className="space-y-2 rounded-lg border border-white/15 p-3">
                      <summary>{source.id} · {source.filename} · Page {source.page}</summary>
                      <p className="text-sm text-gray-300">{source.text}</p>
                      {pdfUrl && <a className="text-sm underline" href={`${pdfUrl}#page=${source.page}`} target="_blank" rel="noreferrer">
                        Open page {source.page}
                      </a>}
                    </details>
                  ))}
                </section>
              )}
            </>
          )}
        </main>
      </div>
    </PageWrapper>
  );
}
