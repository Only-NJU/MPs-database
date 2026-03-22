type Fact = {
  metric_group?: unknown;
  category?: unknown;
  value?: unknown;
  unit?: unknown;
  source?: unknown;
};

export function StatFactsTable({ facts }: { facts: Fact[] }) {
  if (!facts.length) {
    return <p className="empty-hint">暂无统计数据，请先上传统计 CSV、执行聚合，或确认 accession 正确。</p>;
  }
  return (
    <div className="table-wrap">
      <table className="data-table">
        <thead>
          <tr>
            <th>指标组</th>
            <th>类别</th>
            <th>数值</th>
            <th>单位</th>
            <th>来源</th>
          </tr>
        </thead>
        <tbody>
          {facts.map((f, i) => (
            <tr key={i}>
              <td>{String(f.metric_group)}</td>
              <td>{String(f.category)}</td>
              <td>{typeof f.value === "number" ? f.value.toFixed(4) : String(f.value)}</td>
              <td>{String(f.unit)}</td>
              <td>
                <span
                  className={
                    "source-pill " +
                    (String(f.source) === "uploaded"
                      ? "source-pill--uploaded"
                      : String(f.source) === "aggregated"
                        ? "source-pill--aggregated"
                        : "source-pill--other")
                  }
                >
                  {String(f.source)}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
