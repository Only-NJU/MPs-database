import { useState } from "react";
import { Card } from "../components/Card";
import { ErrorPanel } from "../components/ErrorPanel";
import { PageTitle } from "../components/PageTitle";
import { UploadErrorTable } from "../components/UploadErrorTable";
import { uploadMicroplastics } from "../api/client";

type UploadErr = { file: string; row: number; column: string; message: string };

export default function UploadPage() {
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [errText, setErrText] = useState<string | null>(null);
  const [errRows, setErrRows] = useState<UploadErr[] | null>(null);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setBusy(true);
    setErrText(null);
    setErrRows(null);
    setMsg(null);
    const fd = new FormData(e.currentTarget);
    try {
      const data = await uploadMicroplastics(fd);
      if (data.status === "error") {
        setErrRows(Array.isArray(data.errors) ? data.errors : []);
        return;
      }
      setMsg(
        `成功：accession=${data.dataset_accession}，version=${data.version}，导入 ${data.imported_records} 条颗粒记录。请在「数据集与统计」页查询。`
      );
      e.currentTarget.reset();
    } catch (ex: unknown) {
      setErrText(ex instanceof Error ? ex.message : String(ex));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <PageTitle
        subtitle="需同时上传 metadata 与 microplastics 两个 CSV。模板：metadata · microplastics"
      >
        微塑料原始数据上传
      </PageTitle>
      <p style={{ color: "var(--color-muted)", marginTop: -8, marginBottom: 16 }}>
        <a href="/api/templates/metadata">下载 Metadata 模板</a>
        {" · "}
        <a href="/api/templates/microplastics">下载 Microplastics 模板</a>
      </p>

      <Card title="上传表单">
        <form onSubmit={onSubmit}>
          <div className="field">
            <label>数据集标题（可选）</label>
            <input type="text" name="title" placeholder="例如：东海表层海水微塑料监测" />
          </div>
          <div className="field">
            <label>论文 DOI（可选）</label>
            <input type="text" name="doi" placeholder="10.xxxx/xxxx" />
          </div>
          <div className="field">
            <label>项目 / 课题编号（可选）</label>
            <input type="text" name="project_id" placeholder="例如：NSFC-xxxx" />
          </div>
          <div className="field">
            <label>已有数据集 ID（可选，用于创建新版本）</label>
            <input type="text" name="existing_accession" placeholder="MPD000001" />
          </div>
          <div className="field">
            <label>Metadata CSV（必填）</label>
            <input type="file" name="metadata_file" accept=".csv" required />
          </div>
          <div className="field">
            <label>Microplastics CSV（必填）</label>
            <input type="file" name="microplastics_file" accept=".csv" required />
          </div>
          <button type="submit" disabled={busy}>
            {busy ? "上传中…" : "提交上传"}
          </button>
        </form>
      </Card>

      {msg && <div className="success-banner">{msg}</div>}

      {errRows && errRows.length > 0 && (
        <Card title="校验错误（请对照表格修正 CSV 后重试）">
          <UploadErrorTable errors={errRows} />
        </Card>
      )}

      {errText && <ErrorPanel title="请求失败">{errText}</ErrorPanel>}
    </div>
  );
}
