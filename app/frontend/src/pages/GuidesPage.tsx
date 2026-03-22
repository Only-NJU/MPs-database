import { useEffect, useState } from "react";
import { Card } from "../components/Card";
import { ErrorPanel } from "../components/ErrorPanel";
import { PageTitle } from "../components/PageTitle";
import { fetchGuideMarkdown, listGuides } from "../api/client";

type GuideItem = {
  id: string;
  title: string;
  filename: string;
  type: "pdf" | "markdown";
  url: string;
};

export default function GuidesPage() {
  const [items, setItems] = useState<GuideItem[]>([]);
  const [text, setText] = useState<string | null>(null);
  const [sel, setSel] = useState<GuideItem | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    listGuides()
      .then((d: { items: GuideItem[] }) => {
        setItems(d.items ?? []);
        if (d.items?.[0]) setSel(d.items[0]);
      })
      .catch((e: Error) => setErr(e.message))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    if (!sel || sel.type === "pdf") {
      setText(null);
      return;
    }
    fetchGuideMarkdown(sel.url)
      .then(setText)
      .catch((e: Error) => setErr(e.message));
  }, [sel]);

  return (
    <div>
      <PageTitle subtitle="静态资源由后端 /static/guides 提供；开发环境通过 Vite 代理访问。">
        微塑料检测指南
      </PageTitle>

      {loading && <p style={{ color: "var(--color-muted)" }}>加载中…</p>}
      {err && <ErrorPanel title="加载失败">{err}</ErrorPanel>}

      <Card title="选择文档">
        {items.length === 0 && !loading ? (
          <p className="empty-hint">暂无指南文件。请将 PDF 或 Markdown 放入后端 app/assets/guides/。</p>
        ) : (
          <>
            <div className="field">
              <label>文档</label>
              <select
                value={sel?.id ?? ""}
                onChange={(e) => {
                  const g = items.find((x) => x.id === e.target.value);
                  setSel(g ?? null);
                }}
              >
                {items.map((g) => (
                  <option key={g.id} value={g.id}>
                    {g.title} ({g.type})
                  </option>
                ))}
              </select>
            </div>
            {sel?.type === "pdf" && (
              <p style={{ marginBottom: 0 }}>
                <a className="btn-pdf" href={sel.url} target="_blank" rel="noreferrer">
                  在新窗口打开 PDF
                </a>
              </p>
            )}
          </>
        )}
      </Card>

      {sel?.type === "markdown" && text && (
        <Card title={sel.title}>
          <pre className="guide-prose">{text}</pre>
        </Card>
      )}
    </div>
  );
}
