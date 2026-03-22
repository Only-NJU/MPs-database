type Row = { file: string; row: number; column: string; message: string };

export function UploadErrorTable({ errors }: { errors: Row[] }) {
  if (!errors.length) return null;
  return (
    <div className="table-wrap">
      <table className="data-table">
        <thead>
          <tr>
            <th>文件</th>
            <th>行</th>
            <th>列</th>
            <th>说明</th>
          </tr>
        </thead>
        <tbody>
          {errors.map((e, i) => (
            <tr key={i}>
              <td>{e.file}</td>
              <td>{e.row}</td>
              <td>{e.column || "—"}</td>
              <td>{e.message}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
