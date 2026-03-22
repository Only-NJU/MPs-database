import { useCallback, useState } from "react";
import { Card } from "../components/Card";
import { ErrorPanel } from "../components/ErrorPanel";
import { JsonPanel } from "../components/JsonPanel";
import { PageTitle } from "../components/PageTitle";
import { StatFactsTable } from "../components/StatFactsTable";
import {
  aggregateStatistics,
  getStatistics,
  llmEvaluate,
  llmHistory,
  uploadStatistics,
} from "../api/client";

export default function DatasetPage() {
  const [accession, setAccession] = useState("");
  const [version, setVersion] = useState("");
  const [stats, setStats] = useState<unknown>(null);
  const [llmResult, setLlmResult] = useState<unknown>(null);
  const [history, setHistory] = useState<unknown>(null);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [forceAgg, setForceAgg] = useState(false);

  const loadStats = useCallback(async () => {
    if (!accession.trim()) {
      setErr("请填写 accession");
      return;
    }
    const t = version.trim();
    const verNum = t === "" ? undefined : parseInt(t, 10);
    if (t !== "" && !Number.isFinite(verNum)) {
      setErr("版本号必须是整数");
      return;
    }
    setBusy(true);
    setErr(null);
    try {
      const data = await getStatistics(accession.trim(), verNum, "all");
      setStats(data);
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }, [accession, version]);

  async function onAggregate() {
    if (!accession.trim()) return;
    const t = version.trim();
    const verNum = t === "" ? undefined : parseInt(t, 10);
    setBusy(true);
    setErr(null);
    try {
      const data = await aggregateStatistics(accession.trim(), verNum, forceAgg);
      alert(data.message ?? "完成");
      await loadStats();
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  async function onUploadStats(file: File | undefined) {
    if (!file || !accession.trim()) return;
    const t = version.trim();
    const verNum = t === "" ? undefined : parseInt(t, 10);
    setBusy(true);
    setErr(null);
    try {
      const data = await uploadStatistics(accession.trim(), file, verNum);
      if (data.status === "error") {
        setErr(JSON.stringify(data.errors, null, 2));
        return;
      }
      await loadStats();
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  async function onLlm() {
    if (!accession.trim()) return;
    const t = version.trim();
    const verNum = t === "" ? undefined : parseInt(t, 10);
    setBusy(true);
    setErr(null);
    try {
      const data = await llmEvaluate(
        accession.trim(),
        ["compliance", "risk", "applicability"],
        verNum
      );
      setLlmResult(data);
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  async function onHistory() {
    if (!accession.trim()) return;
    const t = version.trim();
    const verNum = t === "" ? undefined : parseInt(t, 10);
    setBusy(true);
    setErr(null);
    try {
      const data = await llmHistory(accession.trim(), verNum);
      setHistory(data);
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  const facts = (stats as { facts?: Array<Record<string, unknown>> })?.facts ?? [];
  const siteName = (stats as { site_name?: string })?.site_name;
  const totalFacts = (stats as { total_facts?: number })?.total_facts;

  return (
    <div>
      <PageTitle subtitle="输入数据集 accession，加载统计、上传统计 CSV、从原始颗粒聚合，或运行 LLM 辅助评价。">
        数据集与统计
      </PageTitle>

      <Card title="查询条件">
        <div className="field">
          <label>Dataset accession（如 MPD000001）</label>
          <input
            type="text"
            value={accession}
            onChange={(e) => setAccession(e.target.value)}
            placeholder="MPD000001"
          />
        </div>
        <div className="field">
          <label>版本 version（可选，留空表示该 accession 下最新版本）</label>
          <input
            type="text"
            value={version}
            onChange={(e) => setVersion(e.target.value)}
            placeholder="例如：1"
          />
        </div>
        <button type="button" disabled={busy} onClick={() => void loadStats()}>
          {busy ? "请求中…" : "加载统计"}
        </button>
      </Card>

      <Card title="上传统计 CSV（v1 模板）">
        <p style={{ color: "var(--color-muted)", fontSize: "0.9rem", marginTop: 0 }}>
          需先填写 accession。{" "}
          <a href="/api/templates/statistics">下载 statistics_template_v1.csv</a>
        </p>
        <input
          type="file"
          accept=".csv"
          disabled={busy || !accession.trim()}
          onChange={(e) => void onUploadStats(e.target.files?.[0])}
        />
      </Card>

      <Card title="从原始颗粒自动聚合">
        <p style={{ color: "var(--color-muted)", fontSize: "0.9rem", marginTop: 0 }}>
          按聚合物、形貌、粒径分箱计算占比。若已存在聚合结果，请勾选强制覆盖后再执行。
        </p>
        <label className="checkbox-row">
          <input
            type="checkbox"
            checked={forceAgg}
            onChange={(e) => setForceAgg(e.target.checked)}
          />
          force 覆盖已有聚合结果
        </label>
        <div className="btn-row">
          <button
            type="button"
            className="secondary"
            disabled={busy || !accession.trim()}
            onClick={() => void onAggregate()}
          >
            执行聚合
          </button>
        </div>
      </Card>

      {err && <ErrorPanel title="提示">{err}</ErrorPanel>}

      {stats && (
        <Card title={`统计事实${siteName ? `（${siteName}）` : ""}`}>
          <p className="ok" style={{ marginTop: 0, fontSize: "0.9rem" }}>
            共 {totalFacts ?? 0} 条
          </p>
          <StatFactsTable facts={facts} />
        </Card>
      )}

      <Card title="LLM 合规 / 风险 / 适用性">
        <div className="disclaimer">
          需要环境变量 <code>DASHSCOPE_API_KEY</code> 或 <code>LLM_API_KEY</code>。
          本功能输出由大模型生成，仅供参考，不构成法律或合规结论。
        </div>
        <div className="btn-row">
          <button type="button" disabled={busy || !accession.trim()} onClick={() => void onLlm()}>
            运行评价
          </button>
          <button
            type="button"
            className="secondary"
            disabled={busy || !accession.trim()}
            onClick={() => void onHistory()}
          >
            历史记录
          </button>
        </div>
        {llmResult && <JsonPanel data={llmResult} title="本次评价响应" />}
        {history && <JsonPanel data={history} title="历史列表" />}
      </Card>
    </div>
  );
}
