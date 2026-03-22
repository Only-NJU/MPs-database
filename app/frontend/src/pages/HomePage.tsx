import { Link } from "react-router-dom";

export default function HomePage() {
  return (
    <div>
      <header className="page-title">
        <h1>微塑料检测平台</h1>
        <p className="page-subtitle">
          支持<strong>原始颗粒 CSV 入库</strong>、<strong>统计占比表上传</strong>、从原始记录<strong>自动聚合占比</strong>，
          并可调用大模型进行<strong>合规与风险 / 适用性</strong>辅助分析；检测指南可在线阅读。
        </p>
      </header>

      <div className="cta-grid">
        <Link className="cta-card" to="/upload">
          <h3>原始数据上传</h3>
          <p>同时上传 Metadata 与 Microplastics 两个 CSV，自动写入采样点与颗粒记录。</p>
          <span className="cta-arrow">进入上传 →</span>
        </Link>
        <Link className="cta-card" to="/dataset">
          <h3>数据集与统计</h3>
          <p>按 accession 查看统计长表、上传统计模板、触发聚合或运行 LLM 评价。</p>
          <span className="cta-arrow">打开仪表盘 →</span>
        </Link>
        <Link className="cta-card" to="/guides">
          <h3>检测指南</h3>
          <p>查看平台提供的 Markdown / PDF 指南文档。</p>
          <span className="cta-arrow">阅读指南 →</span>
        </Link>
      </div>

      <p className="footer-note">
        开发时请先启动后端：<code>uvicorn app.main:app --reload --host 127.0.0.1 --port 8000</code>。
        本前端通过 Vite 将 <code>/api</code> 与 <code>/static</code> 代理到 <code>8000</code> 端口。
        LLM 结果仅供参考，不构成法律或合规结论。
      </p>
    </div>
  );
}
