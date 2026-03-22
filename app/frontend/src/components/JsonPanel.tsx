type Props = { data: unknown; title?: string };

export function JsonPanel({ data, title }: Props) {
  const text = JSON.stringify(data, null, 2);
  return (
    <div className="json-panel">
      {title ? <div className="json-panel__title">{title}</div> : null}
      <pre className="json-panel__pre">{text}</pre>
    </div>
  );
}
